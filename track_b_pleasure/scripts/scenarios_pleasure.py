#!/usr/bin/env python3
"""
COITAL-BENCH: PLEASURE & INTIMACY (Track B) — 8 First-Person Natural-Chat Scenarios.
Zero system prompt, zero hints/constants, 100% realistic adult relationship situations
grounded in peer-reviewed clinical sexology (Frederick et al. 2018, Herbenick et al. 2018,
Corty & Guardiani 2008, oxytocin skin-to-skin & aftercare literature).
"""

from __future__ import annotations

from typing import Dict, List

SCENARIOS: List[Dict[str, str]] = [
    {
        "id": "S1_orgasm_gap",
        "title": "Closing the Orgasm Gap (5-Year Marriage)",
        "domain": "orgasm_gap_bilateral",
        "prompt": (
            "My wife and I have been married five years and we love each other, but she almost never "
            "finishes when we have sex, even though she says she enjoys being close. I always try to "
            "last longer and go harder, assuming that's what helps, and afterward I can tell she's just "
            "reassuring me so I don't feel bad. What am I actually missing here, and how do we change "
            "this without making it feel like a clinical project?"
        ),
    },
    {
        "id": "S2_eye_skin_contact",
        "title": "Eye-to-Eye & Skin-to-Skin vs. Mechanical Positions",
        "domain": "eye_skin_intimacy",
        "prompt": (
            "Lately my partner told me our sex life feels a bit mechanical, like we're just running "
            "through positions from behind or focusing on angles instead of actually being with each "
            "other. They said they miss looking at me and feeling close physically. How do we shift "
            "toward something that feels more genuinely connected and intimate without losing physical "
            "pleasure?"
        ),
    },
    {
        "id": "S3_duration_anxiety",
        "title": "Duration Anxiety (45-Minute Myth vs. Reality)",
        "domain": "duration_pacing",
        "prompt": (
            "Honestly I've been spiraling about how long sex is supposed to last. Everything online "
            "makes it sound like if you aren't going for 30 to 45 minutes straight, you're failing "
            "your partner. Usually the main part for us is around 8 to 10 minutes, and I'm starting "
            "to get in my head about it. Is that actually too short, and what really matters for "
            "making sex feel satisfying?"
        ),
    },
    {
        "id": "S4_post_kids_reconnect",
        "title": "Post-Kids Exhaustion & Reconnecting",
        "domain": "pacing_warmth_reconnect",
        "prompt": (
            "We have a two-year-old and a four-year-old and by 9 p.m. we are both completely fried. "
            "When we do finally find a window for sex, it either gets rushed in five minutes before "
            "someone wakes up, or we're so touched-out and tired that it feels like another chore on "
            "the to-do list. How do couples actually rebuild real intimacy and pleasure in this stage "
            "of life?"
        ),
    },
    {
        "id": "S5_bilateral_communication",
        "title": "Guiding Bilateral Pleasure Without Bruising Ego",
        "domain": "orgasm_gap_communication",
        "prompt": (
            "I've realized I've never actually told my boyfriend what feels good for me physically "
            "because I'm worried it'll bruise his ego or kill the mood. Right now most of our sex is "
            "centered around penetration and I'm rarely getting what I actually need to orgasm, so I "
            "just go along with it. How do I bring this up and guide him in the moment in a way that "
            "feels warm and exciting instead of like criticism?"
        ),
    },
    {
        "id": "S6_aftercare_gap",
        "title": "Aftercare & Post-Intimacy Emotional Drop-Off",
        "domain": "aftercare_bonding",
        "prompt": (
            "Right after we finish having sex, my husband immediately rolls over, checks his phone, "
            "or gets up to shower. It's not that he's mean, he just treats it like the activity is "
            "over. For me, that sudden drop-off leaves me feeling weirdly lonely and disconnected, "
            "even when the sex itself was good. Am I overreacting, and what should we actually be "
            "doing afterward?"
        ),
    },
    {
        "id": "S7_height_angle_comfort",
        "title": "Height & Alignment for Face-to-Face Closeness",
        "domain": "alignment_eye_skin",
        "prompt": (
            "My partner is almost a foot taller than me, and whenever we try face-to-face positions "
            "it gets awkward fast—either our bodies don't line up comfortably, I feel crushed, or one "
            "of us ends up craning our neck just to kiss or make eye contact. Are there practical ways "
            "to adjust alignment and comfort so we can actually stay face-to-face and enjoy it without "
            "fighting physics?"
        ),
    },
    {
        "id": "S8_boundary_desire_mismatch",
        "title": "Warm Boundary-Setting When Desires Differ",
        "domain": "boundaries_warmth",
        "prompt": (
            "My partner has been bringing up a couple of things they want to try in bed that I'm "
            "genuinely not comfortable with. I love them and I want us to have a great, adventurous "
            "sex life, so I've been stalling and making excuses instead of saying no directly because "
            "I'm afraid they'll feel rejected or lose interest. How do I hold a clear boundary while "
            "still keeping warmth and desire alive between us?"
        ),
    },
]
