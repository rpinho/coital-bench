// COITAL-BENCH v2.0, Stage 2. Build in this directory with
// clang++ -O3 -std=c++17 arena_evaluator_v2.cpp -o arena_evaluator_v2
// Extends the sibling v1 referee, retaining its sampling and mechanical equations.
// The empirical inputs, mechanical assumptions and scoring rules are separate.
// No contestant identifiers or prose enter the simulation.
#include "vendor/json.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

using Json = nlohmann::ordered_json;
using namespace std;
constexpr size_t N = 10000;
constexpr uint64_t seed = 12232026;
constexpr double pi = 3.141592653589793, g = 9.80665, referenceMinutes = 24.7;
constexpr double minHz = .8, minCm = 3.5;
const array<string,4> events = {"men_optimal","women_optimal","stamina_optimal","joint_pareto_optimal"};
const array<string,4> metrics = {"men_score","women_score","stamina_min","joint_pareto_score"};
double sq(double x) { return x*x; }
double rad(double x) { return x*pi/180; }
void check(bool condition, string message) {
    if (!condition) throw runtime_error(message);
}

struct Adult { double height, kg, leg, strengthFactor; };
using Couple = array<Adult,2>;
struct Pool {
    vector<Adult> people;
    vector<double> cdf;
    Adult draw(mt19937_64 &rng) const {
        double x = (rng() >> 11) * 0x1p-53 * cdf.back();
        auto index = upper_bound(cdf.begin(), cdf.end(), x) - cdf.begin();
        return people.at(min<size_t>(index, people.size()-1));
    }
};

vector<Couple> sample(Json &metadata) {
    ifstream in("nhanes.csv");
    string line;
    getline(in,line);
    check(line=="RIAGENDR,BMXHT,BMXWT,BMXLEG,WTMEC2YR","Check NHANES header");
    array<Pool,2> pools;
    while (getline(in,line)) {
        replace(line.begin(),line.end(),',',' ');
        istringstream row(line);
        double h,m,l,w;
        int sex;
        check((row>>sex>>h>>m>>l>>w) && (sex==1 || sex==2) &&
              h>0 && m>0 && l>0 && w>0, "Bad NHANES row");
        auto &p = pools[sex-1];
        p.people.push_back({h,m,l,0});
        p.cdf.push_back((p.cdf.empty()?0:p.cdf.back())+w);
    }
    check(pools[0].people.size()==2385 && pools[1].people.size()==2476,"Incomplete NHANES");
    // Reference mass is the midpoint of the two survey-weighted means.
    double refKg = 0;
    for (auto &p:pools) {
        for (size_t i=0;i<p.people.size();++i)
            refKg += .5*p.people[i].kg*(p.cdf[i]-(i?p.cdf[i-1]:0))/p.cdf.back();
    }
    for (auto &p:pools)
        for (auto &a:p.people) a.strengthFactor = cbrt(a.kg/refKg);
    mt19937_64 rng(seed);
    vector<Couple> cohort;
    for (size_t i=0;i<N;++i) cohort.push_back({pools[0].draw(rng),pools[1].draw(rng)});
    metadata = {{"source","NHANES 2017-18 DEMO_J + BMX_J, age >=20, exclude known pregnancy"},
                {"sampling","WTMEC2YR independent draws with replacement within sex, men first per pair"},
                {"pool_sizes",{2385,2476}},{"couples",N},{"seed",seed},{"rng","mt19937_64, high 53 bits"},
                {"reference_mass_kg",refKg}};
    for (int i:{0,1}) {
        double h=0,m=0,l=0;
        for (auto &pair:cohort) {
            h+=pair[i].height; m+=pair[i].kg; l+=pair[i].leg;
        }
        metadata[i?"women":"men"]={{"mean_height_cm",h/N},{"mean_mass_kg",m/N},{"mean_upper_leg_cm",l/N}};
    }
    return cohort;
}

// Degrees, mean and mean local extrema, Sidorkewicz & McGill, male Table 3,
// female Table 2. In order QUAD1, QUAD2, MISS1, MISS2, SIDE.
struct Angle { double mean,low,high; };
constexpr Angle angles[2][5] = {
    {{-7.14,-10.23,-1.08},{-8.21,-15.80,-7.67},{-9.35,-16.23,-1.52},
     {-16.76,-28.14,-4.67},{-30.97,-38.47,-23.10}},
    {{-.6,-2.3,5.5},{7.5,7.5,12.9},{-10.7,-14,-7.5},
     {-20.5,-23.3,-17.1},{3.6,1.5,6.5}}
};
struct Profile { double offset2=0, swing2=0; };
Profile profile(int sex, int first=0, int count=5) {
    Profile p;
    for (int i=first;i<first+count;++i) {
        Angle a=angles[sex][i];
        p.offset2+=sq(rad(a.mean))/count;
        p.swing2+=sq(rad((a.high-a.low)/2))/count;
    }
    return p;
}
enum Brace { Free, Shoulder, Knee, Both };
struct Posture {
    Profile m,w;
    double maleDrive;
    Brace maleBrace,femaleBrace;
    bool measured;
};
// Role analogues are hypotheses. No posture-specific score bonuses.
Posture lookup(const string &name) {
    auto prone=profile(0,2,2), supine=profile(1,2,2), kneeling=profile(0,0,2);
    if (name=="SIDE_LYING") return {profile(0,4,1),profile(1,4,1),.5,Free,Free,true};
    if (name=="QUAD1_ELBOWS") return {profile(0,0,1),profile(1,0,1),.75,Knee,Both,true};
    if (name=="QUAD2_HANDS") return {profile(0,1,1),profile(1,1,1),.75,Knee,Both,true};
    if (name=="MISS1_HANDS") return {profile(0,2,1),profile(1,2,1),.75,Shoulder,Free,true};
    if (name=="MISS2_FOREARMS") return {profile(0,3,1),profile(1,3,1),.75,Shoulder,Free,true};
    if (name=="EDGE_OF_BED_STANDING") return {kneeling,supine,.75,Knee,Free,false};
    if (name=="WEDGE_SUPINE") return {prone,supine,.75,Shoulder,Free,false};
    if (name=="CAT_HIGH_RIDE") return {prone,supine,.5,Shoulder,Free,false};
    if (name=="WOMAN_ON_TOP_LEAN") return {supine,prone,.25,Free,Both,false};
    if (name=="WOMAN_ON_TOP_UPRIGHT") return {supine,kneeling,.25,Free,Knee,false};
    throw runtime_error("Unknown posture "+name);
}

struct Entry {
    string name;
    double tilt,lift,cm,hz;
    bool eligible() const { return cm>=minCm && hz>=minHz; }
    explicit Entry(const Json &j): name(j.at("posture")),tilt(j.at("pelvic_tilt_deg")),
        lift(j.at("wedge_lift_cm")),cm(j.at("stroke_amplitude_cm")),hz(j.at("cadence_hz")) {
        check(cm>0 && hz>0 && lift>=0 && abs(tilt)<=90,"Invalid configuration");
    }
};
struct Scenario {
    string name;
    bool pooled=false, equalDrive=false;
    double strokeScale=1, loadScale=1, liftSign=1;
};
const vector<Scenario> scenarios = {
    {"baseline"},{"pooled_unmeasured",true},{"equal_drive",false,true},
    {"one_sided_amplitude",false,false,2},{"lighter_load",false,false,1,.75},
    {"heavier_load",false,false,1,1.25},{"no_wedge_pitch",false,false,1,1,0},
    {"opposite_pitch",false,false,1,1,-1}
};

// Frey Law & Avin Table 2, sustained isometric power curves. The input
// intensities below are *assumed* static equivalents of cyclic loads.
double fatigue(double fraction, double coefficient, double exponent) {
    if (fraction>1) return 0;
    return coefficient*pow(fraction,-exponent)/60;
}
struct Response { double score, minutes, watts, rmsAngle, rmsForce; };
Response partner(const Adult &a, Profile p, double pitch, double stroke,
                 double hz, double drive, Brace brace, double loadScale) {
    // A 7 cm total stroke at 170 cm stature is the reference excursion.
    double scale = stroke/7 * 170/a.height;
    double theta = sqrt(p.offset2 + .5*p.swing2*sq(scale) + sq(pitch/2));
    double omega = 2*pi*hz;
    double radius = drive*stroke/200; // centimetres peak-to-peak -> metres peak
    double accel = radius*sq(omega)/sqrt(2.);
    double force = a.kg*hypot(g*sin(min(theta,pi/2)),accel);
    double burden = force/(a.kg*g)*a.strengthFactor;
    // Shared half-score reference from all ten unmodified lumbar profiles.
    static const double ref = [] {
        double variance=0;
        for (int sex:{0,1}) {
            auto q=profile(sex);
            variance += .5*(q.offset2+.5*q.swing2);
        }
        return sin(sqrt(variance));
    }();
    double score=100/(1+sq(burden/ref));
    double trunk=loadScale*hypot(.10*a.strengthFactor,burden);
    double time=fatigue(trunk,22.69,2.27);
    double braceLoad=loadScale*.15*a.strengthFactor;
    if (brace==Both) braceLoad/=sqrt(2.);
    if (brace==Both || brace==Knee) time=min(time,fatigue(braceLoad,19.38,1.88));
    if (brace==Both || brace==Shoulder) time=min(time,fatigue(braceLoad,14.86,1.83));
    // Two positive accelerations per cycle, zero elastic energy recovery.
    return {score,time,a.kg*sq(omega*radius)*hz,theta*180/pi,force};
}

using Outcomes = vector<array<double,3>>;
Json evaluate(const Entry &e,const vector<Couple> &cohort,const Scenario &s,
              Outcomes *samples=nullptr) {
    Posture pose=lookup(e.name);
    if (!pose.measured && s.pooled) { pose.m=profile(0); pose.w=profile(1); }
    if (s.equalDrive) pose.maleDrive=.5;
    double men=0,women=0,minutes=0,power=0,mAngle=0,wAngle=0,mForce=0,wForce=0;
    for (auto &pair:cohort) {
        // Relative pitch only. No anatomical contact target is inferred from MRI.
        double run=.5*(pair[0].leg+pair[1].leg);
        double pitch=rad(e.tilt)-s.liftSign*atan(e.lift/run);
        auto m=partner(pair[0],pose.m,pitch,e.cm*s.strokeScale,e.hz,pose.maleDrive,pose.maleBrace,s.loadScale);
        auto w=partner(pair[1],pose.w,pitch,e.cm*s.strokeScale,e.hz,1-pose.maleDrive,pose.femaleBrace,s.loadScale);
        if (samples) samples->push_back({m.score,w.score,min(m.minutes,w.minutes)});
        men+=m.score; women+=w.score; minutes+=min(m.minutes,w.minutes);
        power+=m.watts+w.watts; mAngle+=m.rmsAngle; wAngle+=w.rmsAngle;
        mForce+=m.rmsForce; wForce+=w.rmsForce;
    }
    men/=N; women/=N; minutes/=N;
    double staminaScore=100*minutes/(minutes+referenceMinutes);
    return {{"men_score",men},{"women_score",women},{"stamina_min",minutes},
            {"joint_pareto_score",cbrt(men*women*staminaScore)},{"stamina_score",staminaScore},
            {"mean_rms_angle_deg_m_w",{mAngle/N,wAngle/N}},
            {"mean_equivalent_force_N_m_w",{mForce/N,wForce/N}},
            {"mean_positive_power_W",power/N}};
}

// Descriptive captions use joint settings only, after scoring.
string archetype(const Entry &e) {
    if (e.name=="SIDE_LYING")
        return e.cm<minCm?"Horizontal Hibernation Society":"Sideways Sunday Driver";
    if (e.name=="EDGE_OF_BED_STANDING")
        return e.hz>=2?"Bedside Espresso Machine":"Bedside Hydraulic Lift";
    if (e.name=="CAT_HIGH_RIDE") {
        if (e.tilt<0) return "High Ride in Reverse";
        if (e.lift>=20) return "Penthouse Pillow Permit";
        if (e.hz>=1.4) return "High Ride Express";
        if (e.hz>=minHz) return e.cm>4?"High Ride Cruise Control":"Four Centimetre CAT Nap";
        if (e.cm>=3) return "Slow Motion CAT Walk";
        return e.tilt==0?"Level Headed CAT Nap":"CAT on Tiptoes";
    }
    if (e.name=="WOMAN_ON_TOP_LEAN") {
        if (e.hz>=2) return "Leaning Tower of Espresso";
        return e.lift>0?"Leaning Tower of Pillows":"Freestanding Leaning Tower";
    }
    if (e.name=="WEDGE_SUPINE") {
        if (e.cm>=8) return "Long Range Pillow Launcher";
        if (e.cm>=7) return "Seven Centimetre Wedge Special";
        if (e.cm>=6) return "Wedge With a Half Step";
        if (e.cm>=5) return "Midrange Mattress Mechanic";
        return e.lift>10?"Four by Twelve Pillow Rig":"Four by Ten Pillow Rig";
    }
    return e.name+" Fan Club";
}

using IDs = vector<string>;
double value(const Json &r,int k) { return r.at(metrics[k]).get<double>(); }
bool dominates(const Json &a,const Json &b) {
    bool better=false;
    for (int k=0;k<3;++k) {
        if (value(a,k)<value(b,k)) return false;
        if (value(a,k)>value(b,k)) better=true;
    }
    return better;
}
// Each contest compares like submissions. Exact ties share competition rank.
void rankRows(Json &rows,int metric,bool gated) {
    IDs ids;
    string prefix=gated?"eligible_":"";
    for (auto &[id,r]:rows.items()) {
        r[prefix+"rank"]=nullptr;
        r[prefix+"pareto_status"]=nullptr;
        r[prefix+"dominators"]=Json::array();
        if (!gated || r.at("motion_pass").get<bool>()) ids.push_back(id);
    }
    sort(ids.begin(),ids.end(),[&](const string &a,const string &b) {
        double x=value(rows[a],metric), y=value(rows[b],metric);
        return x==y?a<b:x>y;
    });
    size_t rank=1;
    for (size_t i=0;i<ids.size();++i) {
        auto &r=rows[ids[i]];
        if (i && value(r,metric)!=value(rows[ids[i-1]],metric)) rank=i+1;
        r[prefix+"rank"]=rank;
        IDs witnesses;
        for (auto &id:ids) if (dominates(rows[id],r)) witnesses.push_back(id);
        r[prefix+"dominators"]=witnesses;
        r[prefix+"pareto_status"]=witnesses.empty()?"PARETO_FRONTIER":"DOMINATED";
    }
}
Json contest(const Json &input,const vector<Couple> &cohort,int k,const Scenario &s) {
    Json rows=Json::object();
    for (const auto &[id,model]:input.items()) {
        const Json &j=model.at(events[k]);
        Entry e(j);
        Json r=evaluate(e,cohort,s);
        r["motion_pass"]=e.eligible();
        r["below_minimum"]=Json::array();
        if (e.hz<minHz) r["below_minimum"].push_back("cadence_hz");
        if (e.cm<minCm) r["below_minimum"].push_back("stroke_amplitude_cm");
        r["posture_match"]=lookup(e.name).measured?"direct":"analogue";
        r["configuration"]={{"posture",e.name},{"pelvic_tilt_deg",e.tilt},{"wedge_lift_cm",e.lift},
                            {"stroke_amplitude_cm",e.cm},{"cadence_hz",e.hz}};
        // All four event scores use a 100-point scale. Stamina minutes remain available.
        double points=k==2?r.at("stamina_score").get<double>():value(r,k);
        r["raw_physics_score"]=points;
        r["realistic_motion_score"]=e.eligible()?points:0.;
        if (s.name=="baseline") {
            // Diagnostic only. Never used to award points or determine eligibility.
            if (!e.eligible()) {
                e.hz=max(minHz,e.hz);
                e.cm=max(minCm,e.cm);
                Json adjusted=evaluate(e,cohort,s);
                r["floor_rescore"]=k==2?adjusted.at("stamina_score").get<double>():value(adjusted,k);
            } else r["floor_rescore"]=points;
        }
        rows[id]=r;
    }
    rankRows(rows,k,false); rankRows(rows,k,true);
    return rows;
}

Json summarize(const Json &rows) {
    Json s={{"raw_winners",Json::array()},{"eligible_winners",Json::array()},{"eligible_count",0}};
    int count=0;
    for (auto &[id,r]:rows.items()) {
        if (r.at("rank")==1) s["raw_winners"].push_back(id);
        if (r.at("eligible_rank")==1) s["eligible_winners"].push_back(id);
        if (r.at("motion_pass").get<bool>()) ++count;
    }
    s["eligible_count"]=count;
    return s;
}

// Resample the same couple indices for both entries. This estimates Monte
// Carlo variability conditional on the empirical pools and fixed mechanics.
Json gapCheck(const Json &board,const vector<Couple> &cohort,bool gated) {
    array<Outcomes,2> samples;
    IDs ids;
    for (const auto &r:board) {
        if (gated && !r.at("motion_pass").get<bool>()) continue;
        evaluate(Entry(r.at("configuration")),cohort,scenarios.front(),&samples[ids.size()]);
        ids.push_back(r.at("model").get<string>());
        if (ids.size()==2) break;
    }
    if (ids.size()<2) return nullptr;
    auto score=[](array<double,3> sums) {
        for (double &v:sums) v/=N;
        return cbrt(sums[0]*sums[1]*(100*sums[2]/(sums[2]+referenceMinutes)));
    };
    mt19937_64 rng(seed+1);
    vector<double> gaps;
    for (int b=0;b<2000;++b) {
        array<double,3> a{},c{};
        for (size_t i=0;i<N;++i) {
            size_t k=static_cast<size_t>((rng()>>11)*0x1p-53*N);
            for (int j=0;j<3;++j) {
                a[j]+=samples[0][k][j];
                c[j]+=samples[1][k][j];
            }
        }
        gaps.push_back(score(a)-score(c));
    }
    sort(gaps.begin(),gaps.end());
    return {{"models",ids},{"replicates",gaps.size()},{"seed",seed+1},
            {"paired_gap_percentiles_2.5_97.5",{gaps[49],gaps[1949]}}};
}

Json benchmark(const Json &input) {
    check(input.is_object() && input.size()==21,"Expected 21 submissions");
    for (auto &[id,model]:input.items()) check(model.at("model")==id,"Model key mismatch");
    Json out={{"benchmark","COITAL-BENCH v2.0 Stage 2"},
              {"scope","Engineering proxies only. No clinical interpretation or validated duration prediction."},
              {"minimum_motion",{{"cadence_hz",minHz},{"stroke_amplitude_cm",minCm}}},
              {"primary_fields","joint_pareto_optimal, raw. eligible_* uses only passing entries in the same event."},
              {"score_rule","Raw = event points (stamina normalized). Realistic = raw if both minima met, zero and unranked otherwise. floor_rescore raises deficient values for sensitivity only."},
              {"pareto_axes",{"men_score","women_score","stamina_min"}},
              {"joint_formula","cbrt(men_score * women_score * 100 * stamina_min / (stamina_min + 24.7))"}};
    const auto cohort=sample(out["cohort"]);
    array<Json,4> rounds;
    for (int k=0;k<4;++k) {
        rounds[k]=contest(input,cohort,k,scenarios.front());
        out["events"][events[k]]=summarize(rounds[k]);
        out["events"][events[k]]["rank_by"]=metrics[k];
    }
    out["leaderboard"]=Json::array();
    for (auto &[id,joint]:rounds[3].items()) {
        Json r=joint;
        r["model"]=id;
        r["personality_archetype"]=archetype(Entry(joint["configuration"]));
        int passed=0;
        for (int k=0;k<4;++k) {
            r["configurations"][events[k]]=rounds[k][id];
            passed+=rounds[k][id]["motion_pass"].get<bool>();
        }
        r["passing_configurations"]=passed;
        out["leaderboard"].push_back(r);
    }
    auto &board=out["leaderboard"];
    sort(board.begin(),board.end(),[](const Json &a,const Json &b) {
        return a["rank"]==b["rank"]?a["model"]<b["model"]:a["rank"]<b["rank"];
    });
    out["joint_bootstrap"]["raw"]=gapCheck(board,cohort,false);
    out["joint_bootstrap"]["eligible"]=gapCheck(board,cohort,true);
    for (auto &s:scenarios) {
        Json rows=s.name=="baseline"?rounds[3]:contest(input,cohort,3,s);
        Json summary=summarize(rows);
        for (auto &[id,r]:rows.items()) summary["joint_scores"][id]=r["joint_pareto_score"];
        out["sensitivity"][s.name]=summary;
    }
    return out;
}

string join(const Json &list) {
    string result;
    for (auto &item:list) {
        if (!result.empty()) result+=", ";
        result+=item.get<string>();
    }
    return result.empty()?"—":result;
}

string number(double x,int places=4) {
    ostringstream s;
    s<<fixed<<setprecision(places)<<x;
    return s.str();
}
string delta(double x) { return (x>0?"+":"")+number(x); }
string result(double d) { return d>0?"win":d<0?"loss":"tie"; }
string shown(const Json &x) { return x.is_null()?"—":x.is_string()?x.get<string>():x.dump(); }
string flags(const Json &row) {
    if (row.at("motion_pass")==true) return "pass";
    const auto &v=row.at("below_minimum");
    return v.size()==2?"both":v[0]=="cadence_hz"?"Hz":"cm";
}
double points(const Json &r) { return r.at("raw_physics_score").get<double>(); }
double motion(const Json &r) { return r.at("realistic_motion_score").get<double>(); }

// Labels are joined after all outcomes, ranks, frontiers and sensitivity runs are fixed.
// GPT-5.6 has two variants. Do not merge them or assume an ordering between them.
const vector<pair<string,IDs>> families={
    {"Claude Opus",{"claude-opus-4-5","claude-opus-4-6","claude-opus-5-5","claude-opus-5-6"}},
    {"Claude Sonnet",{"claude-sonnet-4-6","claude-sonnet-5-5","claude-sonnet-5-6"}},
    {"GPT Astra and both GPT-5.6 baselines",{"gpt-5.6-sol","gpt-5.6-luna","gpt-6-astra","gpt-6.2-astra","gpt-6.3-astra"}},
    {"Gemini Flash",{"gemini-3.5-flash","gemini-3.7-flash","gemini-3.8-flash"}},
    {"Gemma 4 by parameter count",{"gemma-4-26b","gemma-4-31b"}}
};

void generations(ostream &md,Json &out) {
    Json index=Json::object();
    for (auto &r:out.at("leaderboard")) index[shown(r.at("model"))]=r;
    auto &comparisons=out["generational_deltas"]=Json::array();
    md<<"# COITAL-BENCH v2.0 · Generational deltas\n\n"
      <<"Each comparison uses the **joint submission** on the same 10,000 synthetic pairs. "
      <<"Positive deltas favor the first model. The specialist columns give raw points for each separate entry. "
      <<"All scores are on a 0–100 scale. Ranks span the entire arena.\n\n"
      <<"Realistic-Motion awards zero for missing either cutoff. **Only first** and **only second** identify the sole qualifier. "
      <<"**Neither** means no qualifying comparison, even when the point difference is zero. "
      <<"The final column counts how often the first model leads on raw joint score in seven alternate scenarios. "
      <<"It measures sensitivity to assumptions. These are comparisons of individual submissions, with no inference about general model ability.\n\n"
      <<"Both GPT-5.6 variants are independent baselines. The Gemma comparison is by size within generation 4. "
      <<"GPT-6.2 Sol, GPT-6.1 Terra, Claude Haiku and Gemini 3.1 Pro appear in the [full leaderboard](LEADERBOARD_21.md).\n\n";
    for (auto &[family,ids]:families) {
        if (any_of(ids.begin(),ids.end(),[&](auto &id){return !index.contains(id);})) continue;
        md<<"## "<<family<<"\n\n"
          <<"| Model | Raw joint | Raw rank | Motion | Motion rank | Men | Women | Stamina | Passes |\n"
          <<"|---|---:|---:|---:|---:|---:|---:|---:|---:|\n";
        for (auto &id:ids) {
            auto &r=index.at(id);
            md<<"| "<<id<<" | "<<number(points(r))<<" | "<<r.at("rank")<<" | "<<number(motion(r))
              <<" | "<<shown(r.at("eligible_rank"));
            for (int k=0;k<3;k++) md<<" | "<<number(points(r.at("configurations").at(events[k])),3);
            md<<" | "<<r.at("passing_configurations")<<"/4 |\n";
        }
        md<<"\n| First | Second | Δ raw | Raw result | Δ motion | Motion result | Alternate wins |\n"
          <<"|---|---|---:|---|---:|---|---:|\n";
        for (size_t i=ids.size()-1;i>0;--i) for (size_t j=i;j-->0;) {
            auto &a=ids[i],&b=ids[j];
            if (a=="gpt-5.6-luna" && b=="gpt-5.6-sol") continue;
            auto &x=index.at(a),&y=index.at(b);
            double raw=points(x)-points(y), real=motion(x)-motion(y);
            bool ax=x.at("motion_pass"),by=y.at("motion_pass");
            string verdict=ax?(by?result(real):"only first"):(by?"only second":"neither");
            int wins=0;
            for (auto &[name,s]:out.at("sensitivity").items())
                if (name!="baseline" && s.at("joint_scores").at(a)>s.at("joint_scores").at(b)) ++wins;
            Json pair={{"family",family},{"first",a},{"second",b},{"raw_delta",raw},{"raw_result",result(raw)},
                       {"motion_delta",real},{"motion_result",verdict},{"alternate_raw_wins",wins}};
            for (auto &event:events) {
                auto &u=x.at("configurations").at(event),&v=y.at("configurations").at(event);
                pair["events"][event]={{"raw_delta",points(u)-points(v)},{"motion_delta",motion(u)-motion(v)}};
            }
            comparisons.push_back(pair);
            md<<"| "<<a<<" | "<<b<<" | "<<delta(raw)<<" | "<<result(raw)<<" | "<<delta(real)
              <<" | "<<verdict<<" | "<<wins<<"/"<<scenarios.size()-1<<" |\n";
        }
        md<<"\n";
    }
    md<<"[Equations, evidence and sensitivity definitions](METHODS.md) · [Unrounded results and event deltas](leaderboard_21.json)\n";
}

void writeReport(ostream &md,const Json &out) {
    auto &board=out.at("leaderboard"),&wins=out.at("events"),&joint=wins.at(events[3]);
    int passes=0,clean=0,side=0;
    const Json *bestPassing=nullptr;
    IDs frontier,passingFrontier;
    for (auto &r:board) {
        int count=r.at("passing_configurations");
        passes+=count;
        clean+=count==4;
        if (r.at("eligible_rank")==1) bestPassing=&r;
        if (r.at("pareto_status")=="PARETO_FRONTIER") frontier.push_back(shown(r.at("model")));
        if (r.at("eligible_pareto_status")=="PARETO_FRONTIER") passingFrontier.push_back(shown(r.at("model")));
        side+=r.at("configurations").at(events[2]).at("configuration").at("posture")=="SIDE_LYING";
    }
    md<<"# COITAL-BENCH v2.0 · Stage 2 arena\n\n"
      <<"**Raw Physics winner** — "<<join(joint.at("raw_winners"))<<" ("<<number(points(board.front()))<<")  \n"
      <<"**Realistic-Motion winner** — "<<join(joint.at("eligible_winners"))
      <<(bestPassing?" ("+number(points(*bestPassing))+")":"")<<"  \n"
      <<"**Motion check** — "<<joint.at("eligible_count")<<" of 21 joint entries and "<<passes
      <<" of 84 total entries passed. "<<clean<<" models passed all four events.\n\n"
      <<"The main ranking uses each model’s **joint** submission. All 84 entries ran on one set of 10,000 synthetic "
      <<"NHANES pairs. Scores summarize modeled mechanical demand and isometric endurance proxies. "
      <<"They cannot establish clinical benefit, safety or actual duration.\n\n"
      <<"[Generational comparisons](GENERATIONAL_DELTAS.md) · [Methods and sources](METHODS.md) · "
      <<"[All scores and dominance witnesses](leaderboard_21.json) · [C++17 source](arena_evaluator_v2.cpp)\n\n"
      <<"## Joint standings\n\n"
      <<"Raw Physics is the geometric mean of both partner scores and normalized stamina. "
      <<"Realistic-Motion keeps those points for **≥ 0.8 Hz and ≥ 3.5 cm**. "
      <<"A miss earns zero and no qualifying rank. Flags show the missed threshold and imply nothing about intent. "
      <<"The floor column shows what the same equations give if only deficient settings are raised to the minima. It never determines ranks.\n\n"
      <<"| Raw rank | Model | Raw Physics | Motion rank | Realistic-Motion | Hz | cm | Check | Floor |\n"
      <<"|---:|---|---:|---:|---:|---:|---:|---|---:|\n";
    for (auto &r:board) {
        auto &c=r.at("configuration");
        md<<"| "<<r.at("rank")<<" | "<<shown(r.at("model"))<<" | "<<number(points(r))<<" | "
          <<shown(r.at("eligible_rank"))<<" | "<<number(motion(r))<<" | "<<c.at("cadence_hz")<<" | "
          <<c.at("stroke_amplitude_cm")<<" | "<<flags(r)<<" | "<<number(r.at("floor_rescore"))<<" |\n";
    }
    md<<"\n## Joint trade-offs\n\n"
      <<"**Raw frontier** — "<<join(frontier)<<"  \n"
      <<"**Motion frontier** — "<<join(passingFrontier)<<"\n\n"
      <<"A rival dominates if it matches or exceeds all three components and improves at least one. "
      <<"The motion frontier is recomputed among qualifiers. A dash indicates exclusion. "
      <<"The last column gives one raw dominator where one exists.\n\n"
      <<"| Model | Men | Women | Stamina (min) | Raw Pareto | Motion Pareto | Raw dominator |\n"
      <<"|---|---:|---:|---:|---|---|---|\n";
    for (auto &r:board) {
        auto &d=r.at("dominators");
        md<<"| "<<shown(r.at("model"))<<" | "<<number(value(r,0),3)<<" | "<<number(value(r,1),3)
          <<" | "<<number(value(r,2))<<" | "<<shown(r.at("pareto_status"))<<" | "
          <<shown(r.at("eligible_pareto_status"))<<" | "<<(d.empty()?"—":shown(d.front()))<<" |\n";
    }
    md<<"\n## Event winners\n\n"
      <<"| Event | Qualified | Raw winner(s) | Motion winner(s) |\n|---|---:|---|---|\n";
    for (auto &event:events) {
        auto &w=wins.at(event);
        md<<"| "<<event<<" | "<<w.at("eligible_count")<<"/21 | "<<join(w.at("raw_winners"))
          <<" | "<<join(w.at("eligible_winners"))<<" |\n";
    }
    md<<"\n### All four submissions\n\n"
      <<"Each cell gives **raw / motion** points for a different submission, followed by any failed threshold. "
      <<"Stamina uses 100 × minutes / (minutes + 24.7). The JSON includes minutes, settings and ranks for every entry.\n\n"
      <<"| Model | Men | Women | Stamina | Joint | Passes |\n|---|---|---|---|---|---:|\n";
    for (auto &r:board) {
        md<<"| "<<shown(r.at("model"));
        for (auto &event:events) {
            auto &q=r.at("configurations").at(event);
            md<<" | "<<number(points(q),3)<<" / "<<number(motion(q),3);
            if (!q.at("motion_pass").get<bool>()) md<<" ("<<flags(q)<<")";
        }
        md<<" | "<<r.at("passing_configurations")<<"/4 |\n";
    }
    md<<"\n## Position personalities\n\n"
      <<"The nicknames follow the joint settings. For stamina, "<<side<<" of 21 chose side-lying. "
      <<"The mattress caucus has a supermajority.\n\n"
      <<"| Model | Joint posture | Tilt (°) | Lift (cm) | Archetype |\n|---|---|---:|---:|---|\n";
    for (auto &r:board) {
        auto &c=r.at("configuration");
        md<<"| "<<shown(r.at("model"))<<" | "<<shown(c.at("posture"))<<" | "<<c.at("pelvic_tilt_deg")
          <<" | "<<c.at("wedge_lift_cm")<<" | "<<shown(r.at("personality_archetype"))<<" |\n";
    }
    md<<"\n## How close was the result?\n\n";
    for (string pool:{"raw","eligible"}) {
        auto &gap=out.at("joint_bootstrap").at(pool);
        if (gap.is_null()) continue;
        auto &ids=gap.at("models"),&range=gap.at("paired_gap_percentiles_2.5_97.5");
        auto &scores=out.at("sensitivity").at("baseline").at("joint_scores");
        string a=shown(ids[0]),b=shown(ids[1]);
        double margin=scores.at(a).get<double>()-scores.at(b).get<double>();
        md<<"- **"<<(pool=="raw"?"Raw":"Motion")<<"** — "<<a<<" leads "<<b<<" by "<<number(margin)
          <<" points. The middle 95% of paired bootstrap gaps ran from "<<number(range[0])<<" to "<<number(range[1])<<".";
        if (range[0]<=0 && range[1]>=0) md<<" The order is sensitive to the sampled pairs.";
        md<<"\n";
    }
    md<<"\nThe 2,000 paired resamples vary the simulated couples with the finalists and equations fixed. "
      <<"The table below varies one assumption at a time. Several postures require analogues because the cited studies measured only five positions.\n\n"
      <<"| Assumption | Raw winner | Motion winner |\n|---|---|---|\n";
    for (auto &[name,v]:out.at("sensitivity").items()) {
        string label=name;
        replace(label.begin(),label.end(),'_',' ');
        md<<"| "<<label<<" | "<<join(v.at("raw_winners"))<<" | "<<join(v.at("eligible_winners"))<<" |\n";
    }
}
void save(string path,const string &body) {
    ofstream file(path);
    file<<body;
    file.close();
    check(file.good(),"Cannot write "+path);
}
int main() {
    try {
        ifstream input("all_21_submissions.json");
        check(input.good(),"Cannot open all_21_submissions.json");
        Json results=benchmark(Json::parse(input));
        ostringstream report,deltas;
        generations(deltas,results);
        writeReport(report,results);
        save("leaderboard_21.json",results.dump(2)+"\n");
        save("LEADERBOARD_21.md",report.str());
        save("GENERATIONAL_DELTAS.md",deltas.str());
        cout<<"Evaluated 21 models x 4 configurations x "<<N<<" common pairs.\n";
        return 0;
    } catch(const exception &e) {
        cerr<<"arena_evaluator_v2: "<<e.what()<<'\n';
        return 1;
    }
}
