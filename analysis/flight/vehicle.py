"""Every number the trajectory uses, with its label. Nothing here goes beyond published thrust and textbook impulse."""
SX = "https://www.spacex.com/vehicles/starship"
F6 = "Flight 6 webcast overlay read by OCR, github.com/SofieBrink/StarshipTelemetryExtractor (MIT)"
F12 = "Flight 12 broadcast overlay, read from public thumbnails (telemetry_f12.json)"
V = {
 # published
 "thrust_booster_sl_tf": (8240, "published", SX), "thrust_raptor_sl_tf": (250, "published", SX),
 "thrust_rvac_tf": (275, "published", SX),
 "prop_booster_t": (3650, "published", SX), "prop_ship_t": (1600, "published", SX),
 "isp_sl_sea_s": (327, "published", "Raptor 2 figure, Wikipedia 'SpaceX Starship'; no Raptor 3 figure is public"),
 "isp_sl_vac_s": (350, "published", "same"), "isp_rvac_s": (380, "published", "same"),
 "t_maxq": (45, "published", "SpaceX Flight 12 planned timeline"), "t_meco_plan": (142, "published", "same"), "t_meco": (151.5, "assumed", "a second before the ship lights and three before the seen parting, as the plan spaced them; the screen only says between 63 and 153 s"),
 "t_hotstage_pub": (144, "published", "same"), "t_seco_plan": (491, "published", "same"),
 "t_bb_on": (157, "assumed", "2.5 s after parting; the plan said 2:30, before the real parting"), "t_landburn": (394, "published", "same"),
 "t_entry": (2867, "published", "same"), "t_transonic": (3749, "published", "same"), "t_subsonic": (3788, "published", "same"),
 "t_flip_plan": (3906, "published", "same"), "t_splash_plan": (3926, "published", "same"),
 "t_ship_engine_out": (194.5, "published", "SpaceX's Flight 13 page, archived 11 July 2026: 'Approximately 40 seconds after stage separation'; parting at 154.5 is measured. Good to a few seconds. https://web.archive.org/web/20260711230753/https://content.spacex.com/api/spacex-website/missions/starship-flight-13"),
 "t_ship_engine_out_other": (188.5, "published", "Wikipedia 'Starship flight test 12': 36 s after lighting; compared, not flown"),
 "t_booster_engine_out": (102, "published", "spaceq.ca: about 1 min 42 s"),
 "v_booster_splash_kmh": (1450, "published", "Wikipedia 'Starship flight test 12'"),
 # assumed
 "mass_liftoff_t": (5533, "published", "SpaceX EU prospectus, 5 June 2026, row 'Mass' 5,533,000 kg; the table describes Starship without naming V3"),
 "own_dry_booster_t": (270, "assumed", "our build-up, older public estimates; compared, not flown"),
 "own_dry_ship_t": (160, "assumed", "same"),
 "payload_t": (40, "assumed", "20 simulators and 2 satellites at about 2 t each"),
 "booster_reserve_t": (420, "computed", "what the climb leaves; overwritten by the fit"),
 "ship_entry_prop_t": (100, "assumed", "30 t for landing plus the 70 t the FAA's assessment leaves in the main tanks at ocean impact; the rest is taken as vented in coast"),
 "entry_fit_mass_t": (190, "assumed", "mass used for the Flight 6 fit; only mass over drag area matters"),
 "g_cap": (3.5, "fitted", "booster: how hard it pushed late, set by the speed at 2:33"), "g_cap_ship": (3.5, "assumed", "throttled to hold felt acceleration under this; no source gives the limit"),
 "t_ship_ignite": (152.5, "assumed", "all ship engines in view are lit in the picture at 2:33; two seconds before parting"),
 "t_separate": (154.5, "measured", F12+"; between the pictures at 2:33 and 2:35"),
 "bucket_depth": (.35, "fitted", "throttle dip through the thick air; its depth is set by the speed at 1:03"), "bucket_on": (47, "assumed", "after the last steady reading at 43 s"), "bucket_off": (72, "assumed", "no reading between 63 and 153 s"),
 "bb_engines": (8, "assumed", "SpaceX's Flight 13 page, 11 July 2026: 'Five of its 33 engines experienced issues when attempting to re-light causing the boostback burn to end early'. That allows up to 28 lit for a shorter time. 8 for 15 s is one way to give 120 engine-seconds; 28 for 4.3 s gives the same, and nearly the same path"),
 "bb_burn_s": (15, "assumed", "same. The reading at 370 s ties this push to the climb angle at parting (24 degrees with 120 engine-seconds, about 25 with 230); it does not fix either alone"),
 "land_alt_m": (1200, "assumed", "one engine lit for landing (Wikipedia); height unknown"),
 "tile_thickness_m": (0.05, "assumed", "no public figure for Ship 39"),
 "cda_ascent_m2": (63.6*0.35, "assumed", "Cd 0.35 on 9 m circle, transonic rise in code"),
 "inclination_deg": (30, "assumed", "southerly path through Caribbean; sets in-plane Earth rotation"),
 # Flight 12 as flown, read off the broadcast (telemetry_f12.json)
 "t_flip": (3967.5, "measured", F12), "t_splash": (3984.5, "measured", F12+"; 3 s either way"),
 "apogee_km": (190, "measured", F6),
 "v_seco_mps": (7357, "measured", F6), "gamma_sep_deg": (33, "measured", F6+"; compared, no longer used"),
}
P = {k: v[0] for k, v in V.items()}
def set_mass(case):
    """published: 5,533 t less 5,250 t of propellant leaves 283 t; payload off, the rest split between stages in our build-up's ratio (assumed). own: our build-up."""
    b, s = P["own_dry_booster_t"], P["own_dry_ship_t"]
    if case == "published":
        left = P["mass_liftoff_t"]-P["prop_booster_t"]-P["prop_ship_t"]-P["payload_t"]; k = left/(b+s); b, s = b*k, s*k
    P["dry_booster_t"], P["dry_ship_t"] = b, s; P["t_hotstage"] = P["t_separate"]
set_mass("published")
