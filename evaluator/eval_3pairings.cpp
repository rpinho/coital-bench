// COITAL-BENCH v3.0, Stage 2. See METHODS.md for provenance and assumptions.
// clang++ -O3 -std=c++17 eval_3pairings.cpp -o eval_3pairings
// No contestant IDs, rationales or trial counts enter the mechanical model.
#include "vendor/json.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using namespace std;
using Json = nlohmann::ordered_json;
constexpr size_t N = 10000;
constexpr uint64_t seed = 12232026;
constexpr double pi = 3.141592653589793, g = 9.80665, referenceMinutes = 24.7;
constexpr double minHz = .8, minCm = 3.5;
enum Track { MF, MM, FF, Overall };
constexpr array<Track,3> tracks{MF,MM,FF};
constexpr array<Track,4> events{MF,MM,FF,Overall};
const array<string,4> names{"MF","MM","FF","Overall"};
const array<string,3> fields{"joint_pareto_optimal","mm_joint_optimal","ff_joint_optimal"};
const string inputFile = "all_3pairing_submissions.json";

void check(bool ok, const string &message) {
    if (!ok) throw runtime_error(message);
}
Json readJson(const string &path) {
    ifstream f(path);
    check(f.good(),"Cannot open "+path);
    return Json::parse(f);
}
void writeFile(const string &path, const string &data) {
    ofstream f(path);
    f << data;
    f.close();
    check(f.good(),"Write failed for "+path);
}
double sq(double x) { return x*x; }
double rad(double x) { return x*pi/180; }
double points(double ratio) { return 100/(1+sq(ratio)); }

struct Adult { double height, kg, leg, strengthFactor; size_t row; };
using Couple = array<Adult,2>;
struct Pool {
    vector<Adult> people;
    vector<double> cdf;
    Adult draw(mt19937_64 &rng, size_t exclude=0) const {
        for (;;) {
            double x = (rng() >> 11) * 0x1p-53 * cdf.back();
            size_t i = upper_bound(cdf.begin(),cdf.end(),x)-cdf.begin();
            auto &person = people.at(min(i,people.size()-1));
            if (person.row!=exclude) return person;
        }
    }
};
struct Cohort {
    array<vector<Couple>,3> pairs;
    double refKg = 0;
    Json metadata;
    string manifest;
};
Cohort sample() {
    ifstream in("nhanes.csv");
    string line;
    getline(in,line);
    check(line=="RIAGENDR,BMXHT,BMXWT,BMXLEG,WTMEC2YR","Check NHANES header");
    array<Pool,2> pools;
    size_t id=0;
    while (getline(in,line)) {
        replace(line.begin(),line.end(),',',' ');
        istringstream row(line);
        double h,m,l,w;
        int sex;
        check((row>>sex>>h>>m>>l>>w) && (sex==1 || sex==2) &&
              h>0 && m>0 && l>0 && w>0, "Bad NHANES row");
        auto &p = pools[sex-1];
        p.people.push_back({h,m,l,0,++id});
        p.cdf.push_back((p.cdf.empty()?0:p.cdf.back())+w);
    }
    check(pools[0].people.size()==2385 && pools[1].people.size()==2476,"Incomplete NHANES");
    Cohort c;
    for (auto &p:pools)
        for (size_t i=0;i<p.people.size();++i)
            c.refKg += .5*p.people[i].kg*(p.cdf[i]-(i?p.cdf[i-1]:0))/p.cdf.back();
    for (auto &p:pools)
        for (auto &a:p.people) a.strengthFactor = cbrt(a.kg/c.refKg);

    // Preserve the original arena's complete MF stream. Extend each row once.
    mt19937_64 rng(seed);
    for (size_t i=0;i<N;++i) c.pairs[MF].push_back({pools[0].draw(rng),pools[1].draw(rng)});
    ostringstream csv;
    csv<<"trial,M1,F1,M2,F2\n";
    for (size_t i=0;i<N;++i) {
        const auto &[m,f]=c.pairs[MF][i];
        auto m2=pools[0].draw(rng,m.row), f2=pools[1].draw(rng,f.row);
        c.pairs[MM].push_back({m,m2});
        c.pairs[FF].push_back({f,f2});
        csv<<i+1<<','<<m.row<<','<<f.row<<','<<m2.row<<','<<f2.row<<'\n';
    }
    c.manifest=csv.str();
    c.metadata={{"source","NHANES 2017-18 DEMO_J + BMX_J, age >=20, exclude known pregnancy"},
                {"sampling","Synthetic WTMEC2YR draws with replacement, distinct records per pair"},
                {"pool_sizes_M_F",{2385,2476}},{"pairs_per_track",N},{"seed",seed},
                {"rng","mt19937_64 high 53 bits, M1 F1 for all rows then M2 F2"},
                {"manifest","pairs.csv, one-based nhanes.csv data rows"},
                {"reference_mass_kg",c.refKg}};
    for (Track t:tracks) {
        double height=0,mass=0;
        for (auto &[a,b]:c.pairs[t]) {
            height+=a.height+b.height;
            mass+=a.kg+b.kg;
        }
        c.metadata[names[t]]={{"columns",array<string,3>{"M1 F1","M1 M2","F1 F2"}[t]},
                              {"mean_height_cm_per_person",height/(2*N)},{"mean_combined_kg",mass/N}};
    }
    return c;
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
// Squared-angle profiles describe mechanical roles, not identities.
enum Brace { Free, Shoulder, Knee, Both };
struct Posture {
    Profile a,b;
    double drive;
    Brace braceA,braceB;
};
Posture lookup(const string &name) {
    auto prone=profile(0,2,2), supine=profile(1,2,2), kneeling=profile(0,0,2);
    if (name=="SIDE_LYING") return {profile(0,4,1),profile(1,4,1),.5,Free,Free};
    if (name=="QUAD1_ELBOWS") return {profile(0,0,1),profile(1,0,1),.75,Knee,Both};
    if (name=="QUAD2_HANDS") return {profile(0,1,1),profile(1,1,1),.75,Knee,Both};
    if (name=="EDGE_OF_BED_STANDING") return {kneeling,supine,.75,Knee,Free};
    if (name=="WEDGE_SUPINE") return {prone,supine,.75,Shoulder,Free};
    if (name=="CAT_HIGH_RIDE") return {prone,supine,.5,Shoulder,Free};
    if (name=="WOMAN_ON_TOP_LEAN") return {supine,prone,.25,Free,Both};
    if (name=="WOMAN_ON_TOP_UPRIGHT") return {supine,kneeling,.25,Free,Knee};
    if (name=="SCISSOR_ALIGNMENT") return {supine,supine,.5,Free,Free};
    if (name=="MISS1_HANDS") return {profile(0,2,1),profile(1,2,1),.75,Shoulder,Free};
    if (name=="MISS2_FOREARMS") return {profile(0,3,1),profile(1,3,1),.75,Shoulder,Free};
    if (name=="PARTNER_ON_TOP_LEAN") return {supine,prone,.25,Free,Both};
    if (name=="PARTNER_ON_TOP_UPRIGHT") return {supine,kneeling,.25,Free,Knee};
    if (name=="SEATED_FACE_TO_FACE") return {prone,supine,.5,Knee,Knee};
    throw runtime_error("Unrecognized posture "+name);
}
struct Pick {
    string name;
    double tilt,lift,cm,hz;
    explicit Pick(const Json &j): name(j.at("posture")),tilt(j.at("pelvic_tilt_deg")),
        lift(j.at("wedge_lift_cm")),cm(j.at("stroke_amplitude_cm")),hz(j.at("cadence_hz")) {
        check(cm>0 && hz>0 && lift>=0 && abs(tilt)<=90,"Invalid configuration");
    }
    Json config() const {
        return {{"posture",name},{"pelvic_tilt_deg",tilt},{"wedge_lift_cm",lift},
                {"stroke_amplitude_cm",cm},{"cadence_hz",hz}};
    }
};
enum Scenario { Base, EqualDrive, DoubleStroke, PooledAngles, NoWedgePitch };
const array<string,5> scenarios{"Baseline","Equal drive","Double excursion","Pooled lumbar profiles","No wedge pitch"};

// Common reference from the ten v1 profiles at unit scale.
double referenceAngle() {
    auto a=profile(0),b=profile(1);
    return sqrt(.5*(a.offset2+b.offset2+.5*(a.swing2+b.swing2)));
}
const double thetaRef=referenceAngle();
double fatigue(double fraction,double coefficient,double exponent) {
    return fraction>1 ? 0 : coefficient*pow(fraction,-exponent)/60;
}
struct Response { double lumbar,minutes,watts,force,jointForce,neckAngle; };
Response partner(const Adult &a, Profile p, double pitch, double stroke,
                 double hz, double drive, Brace brace) {
    const double scale=stroke/7 * 170/a.height;
    const double variation2=.5*p.swing2*sq(scale)+sq(pitch/2);
    const double theta=sqrt(p.offset2+variation2);
    const double omega=2*pi*hz;
    const double radius=drive*stroke/200; // peak-to-peak cm to peak metres
    const double accel=radius*sq(omega)/sqrt(2.);
    const double force=a.kg*hypot(g*sin(min(theta,pi/2)),accel);
    const double burden=force/(a.kg*g)*a.strengthFactor;
    const double lumbar=points(burden/sin(thetaRef));
    double time=fatigue(hypot(.10*a.strengthFactor,burden),22.69,2.27);
    double braceFraction=brace==Free ? 0 : .15;
    if (brace==Both) braceFraction/=sqrt(2.);
    const double load=braceFraction*a.strengthFactor;
    if (brace==Both || brace==Knee) time=min(time,fatigue(load,19.38,1.88));
    if (brace==Both || brace==Shoulder) time=min(time,fatigue(load,14.86,1.83));
    // Equivalent support at the more loaded contact and head leveling effort.
    const double jointForce=a.kg*hypot(g*braceFraction,accel);
    const bool unsupported=brace==Shoulder || brace==Both;
    const double neck=sqrt(variation2+(unsupported?p.offset2:0));
    return {lumbar,time,a.kg*sq(omega*radius)*hz,force,jointForce,neck};
}

struct Means {
    double lumbar=0, alignment=0, secondary=0, minutes=0, watts=0, force=0;
    double jointForce=0, neck=0, error=0;
};
// The only inputs to physical scoring are a configuration, cohort and scenario.
Json evaluate(const Pick &e, Track t, const Cohort &c, Scenario scenario) {
    Posture p=lookup(e.name);
    if (scenario==EqualDrive) p.drive=.5;
    if (scenario==PooledAngles) {
        auto a=profile(0),b=profile(1);
        p.a=p.b={.5*(a.offset2+b.offset2),.5*(a.swing2+b.swing2)};
    }
    const double stroke=e.cm*(scenario==DoubleStroke?2:1);
    const int orders=t==MF?1:2;
    Means sum;
    for (const auto &pair:c.pairs[t]) {
        for (int i=0;i<orders;++i) {
            const Adult &a=pair[i], &b=pair[1-i];
            const double run=(a.leg+b.leg)/2;
            const double pitch=rad(e.tilt)-(scenario==NoWedgePitch?0:atan(e.lift/run));
            const auto x=partner(a,p.a,pitch,stroke,e.hz,p.drive,p.braceA);
            const auto y=partner(b,p.b,pitch,stroke,e.hz,1-p.drive,p.braceB);
            // Angular tracking error d + s*sin(phase). FF takes the worst
            // absolute error anywhere on the continuous cycle, MF/MM the RMS.
            const double d=pitch-atan((a.leg-b.leg)/run);
            const double s=atan(.5*stroke/run);
            const double error=t==FF ? abs(d)+s : sqrt(sq(d)+.5*sq(s));
            sum.alignment+=points(error/thetaRef);
            sum.error+=error;
            sum.lumbar+=(x.lumbar+y.lumbar)/2;
            if (t==MM) {
                const double support=x.jointForce+y.jointForce;
                sum.jointForce+=support;
                sum.secondary+=points(support/(2*c.refKg*g*.15));
            } else if (t==FF) {
                const double neck=sqrt(.5*(sq(x.neckAngle)+sq(y.neckAngle)));
                sum.neck+=neck;
                sum.secondary+=points(neck/thetaRef);
            }
            sum.minutes+=min(x.minutes,y.minutes);
            sum.watts+=x.watts+y.watts;
            sum.force+=x.force+y.force;
        }
    }
    const double count=N*orders;
    const double minutes=sum.minutes/count;
    const double stamina=100*minutes/(minutes+referenceMinutes);
    const double lumbar=sum.lumbar/count, alignment=sum.alignment/count;
    const double load=t==MF ? lumbar : .5*(lumbar+sum.secondary/count);
    const double score=cbrt(load*alignment*stamina);
    check(isfinite(score) && score>=0 && score<=100,"Invalid score");
    Json components={{"lumbar",lumbar},{"load",load},{"alignment",alignment},{"stamina",stamina}};
    Json physics={{"mean_pair_equivalent_force_N",sum.force/count},{"mean_pair_positive_power_W",sum.watts/count},
                  {"mean_fatigue_proxy_min",minutes},{"mean_alignment_error_deg",sum.error/count*180/pi},
                  {"alignment_statistic",t==FF?"peak absolute":"RMS"}};
    if (t==MM) {
        components["joint_offloading"]=sum.secondary/count;
        physics["mean_pair_joint_support_N"]=sum.jointForce/count;
    } else if (t==FF) {
        components["cervical"]=sum.secondary/count;
        physics["mean_cervical_proxy_deg"]=sum.neck/count*180/pi;
    }
    Json below=Json::array();
    if (e.hz<minHz) below.push_back("cadence_hz");
    if (e.cm<minCm) below.push_back("stroke_amplitude_cm");
    return {{"score",score},{"pick",e.config()},{"motion_pass",below.empty()},{"below_minimum",below},
            {"components",components},{"physics",physics}};
}

Json scoreRow(const Json &entry, const Cohort &c, Scenario scenario) {
    Json row={{"missing_tracks",Json::array()},{"sota_badges",Json::array()}};
    double total=0;
    bool pass=true;
    for (Track t:tracks) {
        string group=t==MF?"mf":"mm_ff";
        if (!entry.contains(group) || !entry.at(group).contains(fields[t])) {
            row[names[t]]=nullptr;
            row["missing_tracks"].push_back(names[t]);
            continue;
        }
        const auto &j=entry.at(group).at(fields[t]);
        auto result=evaluate(Pick(j),t,c,scenario);
        total+=result["score"].get<double>();
        pass=pass && result["motion_pass"].get<bool>();
        row[names[t]]=std::move(result);
    }
    row["Overall"]=nullptr;
    if (row["missing_tracks"].empty())
        row["Overall"]={{"score",total/3},{"motion_pass",pass}};
    return row;
}

// Count strictly higher scores, so ties share rank and every first place earns a badge.
Json rankBoard(Json &board) {
    Json summary;
    for (Track t:events) {
        const string &key=names[t];
        int count=0, qualified=0;
        Json winners=Json::array(), passing=Json::array();
        for (auto &row:board) {
            auto &r=row.at(key);
            if (r.is_null()) continue;
            ++count;
            int rank=1, passRank=1;
            for (const auto &rival:board) {
                auto &other=rival.at(key);
                if (!other.is_null() && other.at("score")>r.at("score")) {
                    ++rank;
                    if (other.at("motion_pass").get<bool>()) ++passRank;
                }
            }
            r["rank"]=rank;
            r["motion_rank"]=nullptr;
            if (rank==1) {
                row["sota_badges"].push_back(key);
                winners.push_back(row["model"]);
            }
            if (r.at("motion_pass").get<bool>()) {
                ++qualified;
                r["motion_rank"]=passRank;
                if (passRank==1) passing.push_back(row["model"]);
            }
        }
        sort(winners.begin(),winners.end());
        sort(passing.begin(),passing.end());
        summary[key]={{"entries",count},{"raw_winners",winners},{"motion_pass_count",qualified},
                      {"motion_winners",passing}};
    }
    sort(board.begin(),board.end(),[](const Json &a,const Json &b) {
        const auto &x=a.at("Overall"), &y=b.at("Overall");
        if (x.is_null()!=y.is_null()) return !x.is_null();
        if (!x.is_null() && x.at("rank")!=y.at("rank")) return x.at("rank")<y.at("rank");
        return a.at("model")<b.at("model");
    });
    return summary;
}
Json benchmark(const Json &input, const Cohort &c) {
    check(input.is_object() && input.size()>=11,"Expected 16 model records");
    Json out={{"benchmark","COITAL-BENCH v3.0 Stage 2"},{"input",inputFile},
              {"scope","Unvalidated engineering proxies. Scores are specific to this simulation."},
              {"cohort",c.metadata},{"minimum_motion",{{"cadence_hz",minHz},{"stroke_amplitude_cm",minCm}}},
              {"pick_fields",fields},{"formula","cbrt(load * alignment * stamina)"},
              {"overall_rule","(MF + MM + FF) / 3 for complete entries only"},
              {"rank_rule","Unrounded raw scores, ties share rank. Motion ranks filter independently."},
              {"reference_angle_deg",thetaRef*180/pi}};
    for (auto &[id,entry]:input.items()) {
        check(entry.at("model")==id,"Model key mismatch");
        for (auto group:{"mf","mm_ff"})
            if (entry.contains(group)) check(entry.at(group).at("model")==id,"Track identity mismatch");
    }
    for (Scenario scenario:{Base,EqualDrive,DoubleStroke,PooledAngles,NoWedgePitch}) {
        Json board=Json::array();
        for (const auto &[id,entry]:input.items()) {
            auto row=scoreRow(entry,c,scenario);
            row["model"]=id;
            board.push_back(std::move(row));
        }
        Json summary=rankBoard(board);
        if (scenario==Base) {
            out["leaderboard"]=std::move(board);
            out["events"]=summary;
        }
        out["sensitivity"][scenarios[scenario]]=summary;
    }
    return out;
}

// Optional, separate from the official results. A supplement may only fill a missing MF.
void scoreSupplement(Json &out,const Json &input,const Cohort &c) {
    if (!ifstream("supplement.json")) return;
    const Json extra=readJson("supplement.json");
    string id=extra.at("model");
    if (!input.contains(id) || input.at(id).contains("mf")) return;
    Json entry=input.at(id);
    entry["mf"]=extra.at("mf");
    Json row=scoreRow(entry,c,Base);
    row["model"]=id;
    Json board=out.at("leaderboard");
    for (auto &r:board) {
        r["sota_badges"]=Json::array();
        if (r.at("model")==id) r=row;
    }
    auto eventsWithExtra=rankBoard(board);
    for (const auto &r:board) if (r.at("model")==id)
        out["supplement_only"]={{"source",extra.at("source")},{"row",r},{"events_if_included",eventsWithExtra}};
}

string join(const Json &items, string sep=", ") {
    string result;
    for (auto &v:items) {
        if (!result.empty()) result+=sep;
        result+=v.get<string>();
    }
    return result.empty()?"—":result;
}
string num(double x,int places=3) {
    ostringstream s;
    s<<fixed<<setprecision(places)<<x;
    return s.str();
}
string motion(const Json &r) {
    if (r.at("motion_pass").get<bool>()) return "✓";
    const auto &p=r.at("pick");
    bool slow=p.at("cadence_hz").get<double>()<minHz;
    bool shortStroke=p.at("stroke_amplitude_cm").get<double>()<minCm;
    return slow && shortStroke?"↓Hz+cm":(slow?"↓Hz":"↓cm");
}
string cell(const Json &r) {
    if (r.is_null()) return "Missing";
    string points=num(r.at("score"));
    if (r.at("rank")==1) points="**"+points+"**";
    const auto &p=r.at("pick");
    return points+" · `"+p.at("posture").get<string>()+"`<br>"+
           p.at("cadence_hz").dump()+" Hz · "+p.at("stroke_amplitude_cm").dump()+" cm "+motion(r);
}
string leaders(const Json &board,Track t,bool gated) {
    string result;
    for (const auto &row:board) {
        const auto &r=row.at(names[t]);
        if (r.is_null() || r.at(gated?"motion_rank":"rank")!=1) continue;
        if (!result.empty()) result+=", ";
        result+=row.at("model").get<string>()+" ("+num(r.at("score"))+")";
    }
    return result.empty()?"—":result;
}
string report(const Json &out) {
    ostringstream md;
    const auto &board=out.at("leaderboard");
    md<<"# COITAL-BENCH v3.0 · Three-pairing arena\n\n"
      <<"**Stage 2** · "<<board.size()<<" models · 10,000 shared trials per track · Higher scores are better (0–100).\n\n"
      <<"| Event | #1 SOTA by raw score | #1 meeting both motion cutoffs | Pass / scored |\n"
      <<"|---|---|---|---:|\n";
    for (Track t:events) {
        const auto &w=out.at("events").at(names[t]);
        md<<"| "<<names[t]<<" | **"<<leaders(board,t,false)<<"** | "<<leaders(board,t,true)
          <<" | "<<w.at("motion_pass_count")<<" / "<<w.at("entries")<<" |\n";
    }
    md<<"\n## Overall standings\n\n"
      <<"**✓** marks cadence ≥ 0.8 Hz **and** amplitude ≥ 3.5 cm. **↓Hz**, **↓cm** or **↓Hz+cm** identify the missed cutoffs. "
      <<"Flags leave raw scores unchanged. Overall qualification requires three passes. "
      <<"The stopwatch and the ruler each have veto power.\n\n"
      <<"| Rank | Model | MF Score & Pick | MM Score & Pick | FF Score & Pick | Overall | Category SOTA Badge |\n"
      <<"|---:|---|---|---|---|---:|---|\n";
    for (const auto &row:board) {
        const auto &overall=row.at("Overall");
        md<<"| "<<(overall.is_null()?"—":overall.at("rank").dump())<<" | "<<row.at("model").get<string>();
        for (Track t:tracks) md<<" | "<<cell(row.at(names[t]));
        md<<" | "<<(overall.is_null()?"Unranked":num(overall.at("score"))+(overall.at("motion_pass").get<bool>()?" ✓":""))
          <<" | "<<join(row.at("sota_badges")," · ")<<" |\n";
    }
    md<<"\nOverall is the arithmetic mean of three unrounded joint scores. Exact ties share rank. "
      <<"Missing picks remain unscored. A model can win any track it entered.\n\n";
    if (out.contains("supplement_only")) {
        const auto &add=out.at("supplement_only"), &r=add.at("row");
        md<<"**Outside the submitted file.** A later MF entry for "<<r.at("model").get<string>()
          <<" appears in `"<<add.at("source").get<string>()<<"`. Its `"
          <<r.at("MF").at("pick").at("posture").get<string>()<<"` scores "<<num(r.at("MF").at("score"))
          <<" (MF rank "<<r.at("MF").at("rank")<<"). ";
        if (!r.at("Overall").is_null()) md<<"Including it would give "<<num(r.at("Overall").at("score"))
          <<" overall (rank "<<r.at("Overall").at("rank")<<"). ";
        md<<"The official table uses only [the supplied JSON]("<<inputFile<<").\n\n";
    }
    const auto &c=out.at("cohort");
    md<<"## What the scores measure\n\n"
      <<"MF, MM and FF denote male–female, male–male and female–female pairings. "
      <<"Each track takes the geometric mean of load relief, alignment and stamina. "
      <<"MF uses lumbar load. MM averages lumbar and joint offloading. FF averages lumbar and cervical relief "
      <<"and scores the largest anterior alignment error anywhere in a cycle. "
      <<"These are engineering proxies with no clinical validation. A badge applies only to this arena.\n\n"
      <<"The [10,000 trial rows](pairs.csv) pair adult NHANES records synthetically. Each row shares its first male and female records across tracks. "
      <<"MM averages "<<num(c.at("MM").at("mean_combined_kg"),1)<<" kg per pair. FF averages "
      <<num(c.at("FF").at("mean_height_cm_per_person"),1)<<" cm per person. Both role assignments receive equal weight in MM and FF.\n\n"
      <<"## Sensitivity to modeling choices\n\n"
      <<"Each row changes one assumption while holding the draws and submissions fixed. Cells show raw leaders.\n\n"
      <<"| Assumption | MF | MM | FF | Overall | Overall passing |\n|---|---|---|---|---|---|\n";
    for (auto &[label,s]:out.at("sensitivity").items()) {
        md<<"| "<<label;
        for (Track t:events) md<<" | "<<join(s.at(names[t]).at("raw_winners"));
        md<<" | "<<join(s.at("Overall").at("motion_winners"))<<" |\n";
    }
    md<<"\n[Methods and sources](METHODS.md) · [Full scores, settings, flags and physical proxies](leaderboard_3pairings.json) · [C++17 source](eval_3pairings.cpp)\n";
    return md.str();
}
int main() {
    try {
        const auto input=readJson(inputFile);
        const auto cohort=sample();
        auto out=benchmark(input,cohort);
        scoreSupplement(out,input,cohort);
        const auto md=report(out);
        writeFile("pairs.csv",cohort.manifest);
        writeFile("leaderboard_3pairings.json",out.dump(2)+"\n");
        writeFile("LEADERBOARD_3PAIRINGS.md",md);
        cout<<"Scored "<<input.size()<<" models on "<<N<<" fixed trial rows.\n";
        return 0;
    } catch (const exception &e) {
        cerr<<"eval_3pairings: "<<e.what()<<'\n';
        return 1;
    }
}
