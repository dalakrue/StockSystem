#!/usr/bin/env python3
"""overlays_dec10.py Dec10 R1-R4: 24 designs (6/round, double R30's 3).
A fib lags, B prime lags, C Dec calendar, D currency bloc, E vol regime,
F price level, G momentum decay, H stretch/mean-reversion, I calendar2,
J bloc x indicator, K shifted thresholds, L long memory.
Single-step only. Stored M5, H1 derived from M5, RR1:3 in driver."""
import os, sys, math, datetime as _dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import overlays_z30 as O30
import core.pc_score as ENG

def _sgn(r): return 0 if (r is None or r == 0) else (1 if r > 0 else -1)
def _mag(r, th=(30,80,150,250)):
    if r is None: return 4
    a,b,c,d = th
    return (0 if r<-d else 1 if r<-c else 2 if r<-b else 3 if r<-a else
            4 if r<a else 5 if r<b else 6 if r<c else 7 if r<d else 8)
def _ratio(a,b):
    if a is None or b is None: return 4
    r=a/(abs(b)+20.0)
    return (0 if r<-1.5 else 1 if r<-0.8 else 2 if r<-0.35 else 3 if r<0
            else 4 if r<0.35 else 5 if r<0.8 else 6 if r<1.5 else 7)

class M5FeaturesDec10(O30.M5FeaturesZ30): pass
class H1FromM5_Dec10(O30.H1FromM5_Z30): pass

# token spec: (kind, args...) ; token name d10_<design>_<name>
_SPECS = {}
def _def(design, name, spec): _SPECS["d10_%s_%s"%(design,name)] = spec
def _lags(design, m5, h1):
    for k in m5: _def(design,"m5s%d"%k,("m5sign",k))
    for k in h1: _def(design,"h1s%d"%k,("h1sign",k))

_lags("a",[21,55,144,377],[13,34,89,233])
_def("a","agree",("agree","d10_a_m5s55","d10_a_h1s34"))
_def("a","vote",("m5vote",(21,55,144,377)))
_def("a","epx29",("epxmod",29)); _def("a","epx31",("epxmod",31))
_lags("b",[17,53,167,503],[11,41,131,401])
_def("b","agree",("agree","d10_b_m5s167","d10_b_h1s131"))
_def("b","vote",("m5vote",(17,53,167,503)))
_def("b","domprime",("domprime",)); _def("b","dig5",("digmod",5))
for nm,sp in [("dom8",("dommod",8)),("band4",("domband",4)),
  ("wd_band",("wd_band",)),("xmas",("xmas",)),("yr5",("yrmod",5)),
  ("dom9",("dommod",9)),("wom",("wom",)),("third_wd",("third_wd",)),
  ("m5s72",("m5sign",72)),("m5s216",("m5sign",216)),
  ("h1s60",("h1sign",60)),("agree",("agree","d10_c_m5s72","d10_c_h1s60"))]:
    _def("c",nm,sp)
for nm,sp in [("base",("basegrp",)),("quote",("quotegrp",)),
  ("pair",("pairgrp",)),("cross",("crossnew",)),("alpha_dir",("alpha_dir",)),
  ("bloc_pos",("bloc_pos",)),("bloc_score",("bloc_score",)),
  ("bloc_ret",("bloc_ret",)),("m5s90",("m5sign",90)),
  ("h1s75",("h1sign",75)),("agree",("agree","d10_d_m5s90","d10_d_h1s75")),
  ("epx17",("epxmod",17))]:
    _def("d",nm,sp)
for nm,sp in [("volfine",("volfine",)),("retmag",("retmagnew",)),
  ("m5mag24",("m5mag",24)),("m5mag96",("m5mag",96)),("h1mag60",("h1mag",60)),
  ("ratio1",("m5ratio",24,96)),("ratio2",("m5ratio",96,384)),
  ("sc_vol",("sc_volnew",)),("pos_vol",("pos_vol",)),
  ("ret_vol",("ret_vol",)),("m5s24",("m5sign",24)),("h1s20",("h1sign",20))]:
    _def("e",nm,sp)
for nm,sp in [("epx27",("epxmod",27)),("epx37",("epxmod",37)),
  ("digsum",("digsum",)),("last2m7",("last2mod",7)),
  ("posdec",("posdec",)),("posext",("posextfine",)),
  ("ret_posdec",("ret_posdec",)),("scnew",("scnew",)),
  ("sc_posdec",("sc_posdec",)),("m5s45",("m5sign",45)),
  ("h1s45",("h1sign",45)),("agree",("agree","d10_f_m5s45","d10_f_h1s45"))]:
    _def("f",nm,sp)
for nm,sp in [("curv1",("m5curv",18,72,4)),("curv2",("m5curv",54,324,6)),
  ("hcurv1",("h1curv",15,60,4)),("hcurv2",("h1curv",45,270,6)),
  ("vote",("m5vote",(18,54,162,486))),("m5s18",("m5sign",18)),
  ("m5s54",("m5sign",54)),("m5s162",("m5sign",162)),
  ("m5s486",("m5sign",486)),("h1s15",("h1sign",15)),
  ("h1s45",("h1sign",45)),("h1s135",("h1sign",135))]:
    _def("g",nm,sp)
for nm,sp in [("stretch",("stretch",)),("str_ret",("str_ret",)),
  ("str_sc",("str_sc",)),("dist_sign",("dist_sign",)),
  ("retmag_str",("retmag_str",)),("sc_str2",("sc_str2",)),
  ("m5mag54",("m5mag",54)),("h1mag45",("h1mag",45)),
  ("m5s54",("m5sign",54)),("h1s45",("h1sign",45)),
  ("agree",("agree","d10_h_m5s54","d10_h_h1s45")),("midband",("midband",))]:
    _def("h",nm,sp)
for nm,sp in [("dom7",("dommod",7)),("dom11",("dommod",11)),
  ("wom_wd",("wom_wd",)),("band6",("domband",6)),("yr4",("yrmod",4)),
  ("to31b",("to31band",)),("wd_third2",("wd_third2",)),
  ("m5s108",("m5sign",108)),("h1s90",("h1sign",90)),
  ("agree",("agree","d10_i_m5s108","d10_i_h1s90")),
  ("epx21",("epxmod",21)),("dig3",("digmod",3))]:
    _def("i",nm,sp)
for nm,sp in [("bloc_h1",("bloc_h1",)),("alpha_m5",("alpha_m5",)),
  ("cross_vote",("cross_vote",)),("base_m5",("base_m5",)),
  ("quote_h1",("quote_h1",)),("bloc_ret",("bloc_ret",)),
  ("m5s135",("m5sign",135)),("h1s112",("h1sign",112)),
  ("agree",("agree","d10_j_m5s135","d10_j_h1s112")),
  ("vote",("m5vote",(45,135,405))),("pos_alpha",("pos_alpha",)),
  ("sc_cross",("sc_cross",))]:
    _def("j",nm,sp)
for nm,sp in [("retshift",("retshift",)),("scshift",("scshift",)),
  ("pos5",("pos5",)),("pos_scshift",("pos_scshift",)),
  ("ret_scshift",("ret_scshift",)),("volshift",("volshift",)),
  ("m5mag36",("m5mag",36)),("m5mag180",("m5mag",180)),
  ("h1mag30",("h1mag",30)),("h1mag150",("h1mag",150)),
  ("agree36",("agree_mag","d10_k_m5mag36","d10_k_h1mag30")),
  ("epx15",("epxmod",15))]:
    _def("k",nm,sp)
for nm,sp in [("m5s900",("m5sign",900)),("m5s1440",("m5sign",1440)),
  ("m5s2160",("m5sign",2160)),("h1s600",("h1sign",600)),
  ("h1s900",("h1sign",900)),("vote",("m5vote",(900,1440,2160))),
  ("m5mag900",("m5mag",900)),("h1mag600",("h1mag",600)),
  ("agree",("agree","d10_l_m5s900","d10_l_h1s600")),
  ("epx41",("epxmod",41)),("epx43",("epxmod",43)),("yr6",("yrmod",6))]:
    _def("l",nm,sp)


# --- Dec10 R3-R4 designs M-X (new families, disjoint A-L + Restart lags) ---
for nm,sp in [("bb96",("basket_sign","BASE",96,"m5")),("qb96",("basket_sign","QUOTE",96,"m5")),
  ("usd96",("basket_sign","USD",96,"m5")),("jpy96",("basket_sign","JPY",96,"m5")),
  ("eurh48",("basket_sign","EUR",48,"h1")),("gbph48",("basket_sign","GBP",48,"h1")),
  ("aud288",("basket_sign","AUD",288,"m5")),("nzd288",("basket_sign","NZD",288,"m5")),
  ("chf96",("basket_sign","CHF",96,"m5")),("cad96",("basket_sign","CAD",96,"m5")),
  ("bvote",("basket_vote","BASE",(24,96,384),"m5")),("bbmag",("basket_mag","BASE",96,"m5"))]:
    _def("m",nm,sp)
for nm,sp in [("s1",("seg_sign",12,60,"m5")),("s2",("seg_sign",60,180,"m5")),
  ("s3",("seg_sign",180,540,"m5")),("s4",("seg_sign",540,1620,"m5")),
  ("pat123",("seg_pat",(12,60,180,540),"m5")),("pat234",("seg_pat",(60,180,540,1620),"m5")),
  ("mag2",("seg_mag",60,180,"m5")),("mag3",("seg_mag",180,540,"m5")),
  ("hs1",("seg_sign",6,24,"h1")),("hs2",("seg_sign",24,72,"h1")),
  ("accel",("seg_accel",(12,60,180),"m5")),
  ("agree",("agree","d10_n_s1","d10_n_hs1"))]:
    _def("n",nm,sp)
for nm,sp in [("vn36",("volnorm",36,"m5")),("vn144",("volnorm",144,"m5")),
  ("vn576",("volnorm",576,"m5")),("hvn24",("volnorm",24,"h1")),
  ("hvn96",("volnorm",96,"h1")),("hvn384",("volnorm",384,"h1")),
  ("segvol1",("seg_vol",36,144,"m5")),("segvol2",("seg_vol",144,576,"m5")),
  ("ret16vn",("ret16_th",(8,20,40,70))),("vnratio",("vn_ratio",36,576,"m5")),
  ("mag144",("mag_th",144,"m5",(20,60,140,260))),
  ("agreevn",("agree_mag","d10_o_vn144","d10_o_hvn96"))]:
    _def("o",nm,sp)
for nm,sp in [("fibdist",("fibdist",)),("posscore",("pos_score",)),
  ("scdigit",("score_digit",)),("retposprod",("ret_pos_prod",)),
  ("scoreret",("score_ret",)),("poscubic",("pos_cubic",)),
  ("posfib",("pos_th",(0.236,0.382,0.618,0.764))),
  ("scnew2",("score_th",(0.90,0.96,0.99))),("ret16new",("ret16_th",(20,70,140,220))),
  ("posretq",("pos_ret_quad",)),("scposprod",("score_pos_prod",)),
  ("agree63",("agree","d10_p_m5s63","d10_p_h1s51"))]:
    _def("p",nm,sp)
_def("p","m5s63",("m5sign",63)); _def("p","h1s51",("h1sign",51))
# p has 14 tokens if agree63 counted with its legs; drop two to keep 12
for _t in ("d10_p_scdigit","d10_p_poscubic"):
    del _SPECS[_t]
for nm,sp in [("fracdig",("px_frac",)),("firstlast",("px_firstlast",)),
  ("pxband",("px_band",)),("sqrtmod",("px_sqrtmod",17)),
  ("revmod",("px_revmod",13)),("digpat",("px_digpat",)),
  ("lastdig",("px_lastdig",)),("middig",("px_middig",)),
  ("logband",("px_logband",)),("pip100",("px_pip100",)),
  ("rounddist",("px_rounddist",)),("agree84",("agree","d10_q_m5s84","d10_q_h1s66"))]:
    _def("q",nm,sp)
_def("q","m5s84",("m5sign",84)); _def("q","h1s66",("h1sign",66))
for _t in ("d10_q_middig","d10_q_logband"):
    del _SPECS[_t]
for nm,sp in [("xmasdist",("cal_xmas",)),("soldist",("cal_solstice",)),
  ("doy9",("cal_doy_mod",9)),("doy13",("cal_doy_mod",13)),
  ("domwd7",("cal_domwd",7)),("domwdp11",("cal_domwd_prod",11)),
  ("yrdig",("cal_yr_digit",)),("domwdpar",("cal_domwd_parity",)),
  ("to31m4",("cal_to31_mod",4)),("woy5",("cal_woy_mod",5)),
  ("domsq17",("cal_dom_sq",17)),("agree126",("agree","d10_r_m5s126","d10_r_h1s105"))]:
    _def("r",nm,sp)
_def("r","m5s126",("m5sign",126)); _def("r","h1s105",("h1sign",105))
for _t in ("d10_r_doy13","d10_r_woy5"):
    del _SPECS[_t]
for nm,sp in [("relb96",("basket_rel_sign","BASE",96,"m5")),
  ("relq96",("basket_rel_sign","QUOTE",96,"m5")),
  ("relbmag",("basket_rel_mag","BASE",96,"m5")),
  ("relbh48",("basket_rel_sign","BASE",48,"h1")),
  ("relvote",("rel_vote",(24,96,384),"m5")),
  ("spread",("basket_spread",96,"m5")),
  ("usdrel",("basket_rel_sign","USD",96,"m5")),
  ("jpyrel",("basket_rel_sign","JPY",96,"m5")),
  ("eurrel",("basket_rel_sign","EUR",96,"m5")),
  ("relseg",("rel_seg",60,180,"m5")),
  ("agree_rel",("agree","d10_s_relb96","d10_s_spread")),
  ("relmagh",("basket_rel_mag","BASE",48,"h1"))]:
    _def("s",nm,sp)
for nm,sp in [("maxsig",("seg_max",(12,60,180,540),"m5","signed")),
  ("maxabs",("seg_max",(12,60,180,540),"m5","abs")),
  ("minsig",("seg_max",(12,60,180,540),"m5","min")),
  ("order",("seg_order",(12,60,180,540),"m5")),
  ("range",("seg_range",(12,60,180,540),"m5")),
  ("segsum",("seg_sign",12,540,"m5")),
  ("hmax",("seg_max",(6,24,72,216),"h1","signed")),
  ("lastfirst",("seg_lastfirst",(12,60,180,540),"m5")),
  ("hpat",("seg_pat",(6,24,72,216),"h1")),
  ("m5s150",("m5sign",150)),("h1s120",("h1sign",120)),
  ("agree150",("agree","d10_t_m5s150","d10_t_h1s120"))]:
    _def("t",nm,sp)
for nm,sp in [("mag48",("mag_th",48,"m5",(15,45,100,180))),
  ("mag192",("mag_th",192,"m5",(30,90,200,340))),
  ("hmag36",("mag_th",36,"h1",(25,75,160,280))),
  ("hmag144",("mag_th",144,"h1",(40,120,260,420))),
  ("ret16q",("ret16_th",(12,38,85,150))),
  ("scq",("score_th",(0.895,0.955,0.992))),
  ("posq2",("pos_th",(0.17,0.37,0.63,0.83))),
  ("volq",("vol_th",(18,48,95,170))),
  ("agreemag",("agree_mag","d10_u_mag48","d10_u_hmag36")),
  ("m5s75",("m5sign",75)),("h1s63",("h1sign",63)),
  ("agree75",("agree","d10_u_m5s75","d10_u_h1s63"))]:
    _def("u",nm,sp)
for nm,sp in [("p_domwd",("parity","dom_wd")),("p_domsym",("parity","dom_sym")),
  ("p_wdsym",("parity","wd_sym")),("p_3bit",("parity","dom_wd_sym")),
  ("p_yrdom",("parity","yr_dom")),("p_sidedom",("parity","side_dom")),
  ("p_sidewd",("parity","side_wd")),("domwd33",("parity","dom3_wd3")),
  ("symi5",("symi_mod",5)),("symi7",("symi_mod",7)),
  ("baselet",("letter_mod","base")),("quotelet",("letter_mod","quote"))]:
    _def("v",nm,sp)
for nm,sp in [("ls1",("seg_sign",720,2160,"m5")),("ls1mag",("seg_mag",720,2160,"m5")),
  ("ls2",("seg_sign",2160,4320,"m5")),("ls3",("seg_sign",4320,8640,"m5")),
  ("hls1",("seg_sign",360,1080,"h1")),("hls2",("seg_sign",1080,2160,"h1")),
  ("lpat",("seg_pat",(720,2160,4320,8640),"m5")),
  ("bb2160",("basket_sign","BASE",2160,"m5")),
  ("rel2160",("basket_rel_sign","BASE",2160,"m5")),
  ("vn4320",("volnorm",4320,"m5")),("m5s2880",("m5sign",2880)),
  ("agreels",("agree","d10_w_ls1","d10_w_hls1"))]:
    _def("w",nm,sp)
for nm,sp in [
  ("x_basket_seg",("inter",("basket_sign","BASE",96,"m5"),("seg_sign",12,60,"m5"))),
  ("x_rel_sc",("inter",("basket_rel_sign","BASE",96,"m5"),("score_th",(0.90,0.96,0.99)))),
  ("x_bvote_pos",("inter",("basket_vote","BASE",(24,96,384),"m5"),("pos_th",(0.25,0.5,0.75,0.9)))),
  ("x_usd_ret",("inter",("basket_sign","USD",96,"m5"),("ret16_th",(20,70,140,220)))),
  ("x_jpy_pos",("inter",("basket_sign","JPY",96,"m5"),("fibdist",))),
  ("x_accel_sc",("inter",("seg_accel",(12,60,180),"m5"),("score_th",(0.90,0.96,0.99)))),
  ("x_vn_basket",("inter",("volnorm",144,"m5"),("basket_sign","QUOTE",96,"m5"))),
  ("x_fib_rel",("inter",("fibdist",),("basket_rel_sign","BASE",96,"m5"))),
  ("x_xmas_basket",("inter",("cal_xmas",),("basket_sign","BASE",96,"m5"))),
  ("x_par_seg",("inter",("parity","dom_wd"),("seg_sign",60,180,"m5"))),
  ("x_round_rel",("inter",("px_rounddist",),("basket_rel_sign","QUOTE",96,"m5"))),
  ("x_spread_pat",("inter",("basket_spread",96,"m5"),("seg_pat",(12,60,180,540),"m5")))]:
    _def("x",nm,sp)


# --- Dec10 R5-R6 designs aa-al (new families, disjoint a-x) ---
for nm,sp in [("ep7",("epochmod",7)),("ep11",("epochmod",11)),
  ("ep13",("epochmod",13)),("ep17",("epochmod",17)),("ep19",("epochmod",19)),
  ("ep23",("epochmod",23)),("eph29",("epochhourmod",29)),
  ("eph31",("epochhourmod",31)),("epwd9",("epochwd",9)),
  ("epdom8",("epochdom",8)),("epyr5",("epochyr",5)),
  ("epmix",("epochmix",))]:
    _def("aa",nm,sp)
for nm,sp in [("up24",("upfrac","m5",24)),("up72",("upfrac","m5",72)),
  ("up216",("upfrac","m5",216)),("up648",("upfrac","m5",648)),
  ("run",("runlen","m5")),("hrun",("runlen","h1")),
  ("chg72",("signchg","m5",72)),("chg216",("signchg","m5",216)),
  ("hup12",("upfrac","h1",12)),("hup36",("upfrac","h1",36)),
  ("segshare",("segmaxshare",(12,60,180,540),"m5")),
  ("updiff",("updiff",24,216))]:
    _def("ab",nm,sp)
for nm,sp in [("rk24",("rankret","m5",24)),("rk96",("rankret","m5",96)),
  ("rk384",("rankret","m5",384)),("rk1536",("rankret","m5",1536)),
  ("hrk24",("rankret","h1",24)),("hrk96",("rankret","h1",96)),
  ("rkchg",("rankchg",24,384)),("rkext",("rankext",96)),
  ("rkagree",("agree","d10_ac_rk24","d10_ac_rk384")),
  ("rksc",("rank_sc",96)),("rkpos",("rank_pos",96)),
  ("rkdir",("rank_dir",384))]:
    _def("ac",nm,sp)
for nm,sp in [("beta96",("betaratio","BASE",96,"m5")),
  ("beta384",("betaratio","BASE",384,"m5")),
  ("betaq96",("betaratio","QUOTE",96,"m5")),
  ("betausd",("betaratio","USD",96,"m5")),
  ("agrbase",("agreeseg","BASE",(12,60,180,540),"m5")),
  ("agrusd",("agreeseg","USD",(12,60,180,540),"m5")),
  ("agrjpy",("agreeseg","JPY",(12,60,180,540),"m5")),
  ("hbeta48",("betaratio","BASE",48,"h1")),
  ("betadiff",("betadiff",96)),("agrquote",("agreeseg","QUOTE",(12,60,180,540),"m5")),
  ("betaext",("betaext",96)),("agrdiff",("agreediff",))]:
    _def("ad",nm,sp)
for nm,sp in [("vr1",("volratio",24,96,"m5")),("vr2",("volratio",96,384,"m5")),
  ("vr3",("volratio",384,1536,"m5")),("hvr1",("volratio",12,48,"h1")),
  ("hvr2",("volratio",48,192,"h1")),("vshape",("volshape",(24,96,384,1536),"m5")),
  ("segvr",("segvolratio",12,60,180,"m5")),("segvr2",("segvolratio",60,180,540,"m5")),
  ("vrret",("volratio_ret",96)),("vrpos",("volratio_pos",96)),
  ("vrmax",("volmax",(24,96,384,1536),"m5")),("vrmin",("volmin",(24,96,384,1536),"m5"))]:
    _def("ae",nm,sp)
for nm,sp in [("eff96",("efficiency",96,"m5")),("eff384",("efficiency",384,"m5")),
  ("eff1536",("efficiency",1536,"m5")),("heff48",("efficiency",48,"h1")),
  ("z1",("zratio",24,384,"m5")),("z2",("zratio",96,1536,"m5")),
  ("hz1",("zratio",12,192,"h1")),("effsign",("eff_sign",384)),
  ("effpos",("eff_pos",384)),("pathshare",("pathshare",(12,60,180,540),"m5")),
  ("effchg",("effchg",96,384)),("zext",("zext",96,1536))]:
    _def("af",nm,sp)
for nm,sp in [("crb96",("ccyrank","BASE",96,"m5")),("crb384",("ccyrank","BASE",384,"m5")),
  ("crq96",("ccyrank","QUOTE",96,"m5")),("crusd",("ccyrank","USD",96,"m5")),
  ("crjpy",("ccyrank","JPY",96,"m5")),("creur",("ccyrank","EUR",96,"m5")),
  ("crdiff96",("ccyrankdiff",96,"m5")),("crdiff384",("ccyrankdiff",384,"m5")),
  ("hcrb48",("ccyrank","BASE",48,"h1")),("crchg",("ccyrankchg",96,384)),
  ("crext",("ccyrankext",96)),("crsc",("ccyrank_sc",96))]:
    _def("ag",nm,sp)
for nm,sp in [("bo1",("breakout",0.9)),("bo2",("breakout",0.75)),
  ("bopos",("bo_pos",96)),("bosc",("bo_sc",)),("boret",("bo_ret",)),
  ("quad3",("quad3",)),("posdist",("posdist",)),("posdist_sc",("posdist_sc",)),
  ("extret",("ext_ret",96)),("extrank",("ext_rank",96)),
  ("midret",("mid_ret",96)),("boagree",("agree","d10_ah_bo1","d10_ah_extret"))]:
    _def("ah",nm,sp)
for nm,sp in [("dfe5",("domendmod",5)),("dfe7",("domendmod",7)),
  ("dfe9",("domendmod",9)),("dim",("daysinmonth",)),
  ("wdrem",("wdremaining",)),("lastwk",("lastweek",)),
  ("dfeband",("domendband",)),("dfewd8",("domendwd",8)),
  ("bizrem",("bizremaining",)),("firstwk",("firstweek",)),
  ("wdocc",("wdoccurrence",)),("monthphase",("monthphase",))]:
    _def("ai",nm,sp)
for nm,sp in [("px7",("pxadjmod",7)),("px11",("pxadjmod",11)),
  ("px13",("pxadjmod",13)),("px17",("pxadjmod",17)),
  ("pxdig9",("pxadjdig",9)),("pxlast2",("pxadjlast2",7)),
  ("pxfrac",("pxadjfrac",)),("pxband2",("pxadjband",)),
  ("pxrev",("pxadjrev",13)),("pxsqrt",("pxadjsqrt",17)),
  ("pxround",("pxadjround",)),("pxfirst",("pxadjfirst",))]:
    _def("aj",nm,sp)
for nm,sp in [
  ("x_eff_rank",("inter",("efficiency",96,"m5"),("rankret","m5",96))),
  ("x_ep_basket",("inter",("epochmod",11),("basket_sign","BASE",96,"m5"))),
  ("x_ccy_vol",("inter",("ccyrank","BASE",96,"m5"),("volratio",24,96,"m5"))),
  ("x_up_bo",("inter",("upfrac","m5",72),("breakout",0.9))),
  ("x_beta_pat",("inter",("betaratio","BASE",96,"m5"),("seg_pat",(12,60,180,540),"m5"))),
  ("x_z_pos",("inter",("zratio",96,1536,"m5"),("pos_th",(0.25,0.5,0.75,0.9)))),
  ("x_rank_ccy",("inter",("rankret","m5",384),("ccyrankdiff",96,"m5"))),
  ("x_run_eff",("inter",("runlen","m5"),("efficiency",384,"m5"))),
  ("x_domend_rank",("inter",("domendmod",7),("rankret","m5",96))),
  ("x_px_up",("inter",("pxadjmod",11),("upfrac","m5",216))),
  ("x_agr_vol",("inter",("agreeseg","BASE",(12,60,180,540),"m5"),("volshape",(24,96,384,1536),"m5"))),
  ("x_epoch_ccy",("inter",("epochmod",13),("ccyrank","USD",96,"m5")))]:
    _def("ak",nm,sp)
for nm,sp in [("lrk2880",("rankret","m5",2880)),("lrk5760",("rankret","m5",5760)),
  ("lcrb",("ccyrank","BASE",2880,"m5")),("leff",("efficiency",5760,"m5")),
  ("lup",("upfrac","m5",2880)),("lep29",("epochmod",29)),
  ("lep31",("epochmod",31)),("lbeta",("betaratio","BASE",1536,"m5")),
  ("lvr",("volratio",1536,6144,"m5")),("lz",("zratio",384,6144,"m5")),
  ("lseg",("seg_sign",1440,5760,"m5")),("lagr",("agreeseg","BASE",(720,2160,4320,8640),"m5"))]:
    _def("al",nm,sp)

_DESIGN_TOKENS = {}
for tok in _SPECS:
    _DESIGN_TOKENS.setdefault(tok.split("_")[1], []).append(tok)
for d in _DESIGN_TOKENS: _DESIGN_TOKENS[d].sort(key=lambda t: list(_SPECS).index(t))

def _families(design):
    t = _DESIGN_TOKENS[design]
    assert len(t) == 12, (design, t)
    combos = [("dir",t[0],t[1]),("sym","dir",t[2]),("dir",t[3],t[4]),
              (t[5],t[6],"dir"),("sym",t[7],"dir"),("dir",t[8],t[9]),
              (t[10],"dir",t[1]),("sym","dir",t[11]),("dir",t[0],t[5]),
              (t[2],t[8],"dir"),("sym",t[3],"dir"),("dir",t[6],t[10])]
    return [("d10_%s%d"%(design,i), c) for i,c in enumerate(combos)]

DESIGNS = {d: _families(d) for d in list("abcdefghijklmnopqrstuvwx") + ["aa","ab","ac","ad","ae","af","ag","ah","ai","aj","ak","al"]}
DESIGN_NAMES = {
 "a":"fibonacci-lags","b":"prime-lags","c":"dec-calendar",
 "d":"currency-bloc","e":"vol-regime","f":"price-level",
 "g":"momentum-decay","h":"stretch-mean-reversion","i":"calendar2",
 "j":"bloc-x-indicator","k":"shifted-thresholds","l":"long-memory",
 "m":"basket-strength","n":"segment-pattern","o":"vol-normalized",
 "p":"score-geometry","q":"price-structure","r":"calendar-astro",
 "s":"cross-relative","t":"path-shape","u":"quantile-thresholds",
 "v":"parity-mix","w":"long-segment","x":"hybrid-interaction",
 "aa":"epoch-clock","ab":"bar-distribution","ac":"cross-rank",
 "ad":"beta-agree","ae":"vol-curve","af":"efficiency-z",
 "ag":"ccy-rank","ah":"breakout-pos","ai":"month-structure",
 "aj":"jpy-price","ak":"interaction-2","al":"long-rank"}
# SL ladders TP=3*SL in 30..99, rotated per design
SLS = {"a":(10.,16.,24.,33.),"b":(11.,18.,27.,32.),"c":(12.,19.,28.,33.),
 "d":(13.,21.,30.,33.),"e":(10.,17.,25.,31.),"f":(14.,22.,29.,33.),
 "g":(10.,15.,23.,33.),"h":(11.,19.,26.,32.),"i":(12.,20.,28.,31.),
 "j":(13.,18.,27.,33.),"k":(10.,16.,22.,30.),"l":(14.,21.,29.,32.),
 "m":(10.,17.,24.,32.),"n":(11.,18.,25.,33.),"o":(12.,19.,26.,31.),
 "p":(13.,20.,27.,32.),"q":(10.,16.,23.,30.),"r":(14.,21.,28.,33.),
 "s":(11.,17.,24.,31.),"t":(12.,18.,25.,32.),"u":(13.,19.,26.,33.),
 "v":(10.,15.,22.,29.),"w":(14.,20.,27.,31.),"x":(11.,16.,23.,30.),
 "aa":(10.,17.,25.,33.),"ab":(11.,18.,26.,32.),"ac":(12.,19.,27.,33.),
 "ad":(13.,20.,28.,31.),"ae":(10.,16.,24.,32.),"af":(14.,21.,29.,33.),
 "ag":(11.,17.,25.,30.),"ah":(12.,18.,26.,33.),"ai":(13.,19.,27.,32.),
 "aj":(10.,15.,23.,31.),"ak":(14.,20.,28.,33.),"al":(11.,16.,24.,30.)}

_GRP = {"AUD":0,"NZD":0,"EUR":1,"GBP":1,"USD":2,"JPY":3,"CHF":4,"CAD":5}
_CACHE = {}
def _tok_val(tok, row, T, feat, m5h1, base):
    # Dec10 R5 fix: id(feat)/id(m5h1) in key. Screen computes tokens on
    # stored-bars features; UNSEEN week-1 walk rebinds overlays to
    # combined-bars features. Without identity, stale screen values hit
    # in week-1 (94u d10_e71/d10_p71 false gUN+1, fresh re-walk gUN0).
    ck = (tok, row.get("sym"), int(T), row.get("side01"), row.get("entry_px"),
          row.get("ret16"), row.get("pos"), row.get("score"),
          id(feat), id(m5h1))
    hit = _CACHE.get(ck)
    if hit is not None: return hit
    v = _tok_val_uncached(tok, row, T, feat, m5h1, base)
    if len(_CACHE) > 60000: _CACHE.clear()
    _CACHE[ck] = v
    return v

_ALLOWED20 = ["AUDCAD","AUDCHF","AUDJPY","AUDNZD","AUDUSD","CHFJPY",
 "EURAUD","EURCAD","EURCHF","EURGBP","EURJPY","EURNZD","EURUSD","GBPJPY",
 "GBPUSD","NZDCAD","NZDUSD","USDCAD","USDCHF","USDJPY"]
def _basket_ret(ccy, sym, k, src, T, feat, m5h1):
    if ccy == "BASE": ccy = sym[:3]
    if ccy == "QUOTE": ccy = sym[3:]
    f = feat if src == "m5" else m5h1
    if f is None: return None
    vals = []
    for s2 in _ALLOWED20:
        if ccy == s2[:3]: r = f._ret(s2, T, k); vals.append(r)
        elif ccy == s2[3:]:
            r = f._ret(s2, T, k); vals.append(-r if r is not None else None)
    vals = [v for v in vals if v is not None]
    return sum(vals)/len(vals) if vals else None
def _seg_ret(a, b, src, sym, T, feat, m5h1):
    f = feat if src == "m5" else m5h1
    if f is None: return None
    ra, rb = f._ret(sym, T, a), f._ret(sym, T, b)
    return None if ra is None or rb is None else rb - ra

def _tok_val_uncached(tok, row, T, feat, m5h1, base):
    if tok not in _SPECS:
        return base[tok]
    return _spec_val(_SPECS[tok], row, T, feat, m5h1, base)

def _spec_val(spec, row, T, feat, m5h1, base):
    kind = spec[0]; sym = row["sym"]
    pos = row.get("pos"); r16 = row.get("ret16") or 0.0
    sc = row.get("score")
    scb = (3 if sc == float("inf") else 0 if (sc is None or not math.isfinite(sc))
           else 1 if sc < 0.91 else 2 if sc < 0.985 else 3)
    pip = int(round((row.get("entry_px") or 0) * 10000))
    day = _dt.datetime.utcfromtimestamp(int(T)); dom = day.day; wd = day.weekday()
    def m5(k): return feat._ret(sym, T, k) if feat is not None else None
    def h1(k): return m5h1._ret(sym, T, k) if m5h1 is not None else None
    if kind == "m5sign": return _sgn(m5(spec[1]))
    if kind == "h1sign": return _sgn(h1(spec[1]))
    if kind == "m5mag": return _mag(m5(spec[1]))
    if kind == "h1mag": return _mag(h1(spec[1]))
    if kind == "m5vote": return sum(_sgn(m5(k)) for k in spec[1]) + len(spec[1])
    if kind == "m5curv":
        a,b = m5(spec[1]), m5(spec[2])
        return 0 if a is None or b is None else _sgn(a*spec[3]-b)
    if kind == "h1curv":
        a,b = h1(spec[1]), h1(spec[2])
        return 0 if a is None or b is None else _sgn(a*spec[3]-b)
    if kind == "m5ratio": return _ratio(m5(spec[1]), m5(spec[2]))
    if kind == "agree":
        a = _tok_val(spec[1],row,T,feat,m5h1,base)
        b = _tok_val(spec[2],row,T,feat,m5h1,base)
        return 0 if a==0 or b==0 else 1 if a==b else 2
    if kind == "agree_mag":
        a = _tok_val(spec[1],row,T,feat,m5h1,base)-4
        b = _tok_val(spec[2],row,T,feat,m5h1,base)-4
        return 0 if a==0 or b==0 else 1 if (a>0)==(b>0) else 2
    if kind == "epxmod": return pip % spec[1]
    if kind == "digmod": return sum(int(c) for c in str(abs(pip))) % spec[1]
    if kind == "digsum": return sum(int(c) for c in str(abs(pip))) % 9
    if kind == "last2mod": return (abs(pip) % 100) % spec[1]
    if kind == "dommod": return dom % spec[1]
    if kind == "domband": return min(spec[1]-1, (dom-1)*spec[1]//31)
    if kind == "domprime": return 1 if dom in (2,3,5,7,11,13,17,19,23,29,31) else 0
    if kind == "wd_band": return wd*4 + min(3,(dom-1)*4//31)
    if kind == "xmas": return 0 if dom<15 else 1 if dom<22 else 2 if dom<25 else 3 if dom<28 else 4
    if kind == "yrmod": return day.year % spec[1]
    if kind == "wom": return (dom-1)//7
    if kind == "third_wd": return (0 if dom<=10 else 1 if dom<=20 else 2)*5 + min(wd,4)
    if kind == "wd_third2": return wd*2 + (1 if dom>20 else 0)
    if kind == "wom_wd": return ((dom-1)//7)*5 + min(wd,4)
    if kind == "to31band": return (31-dom)//3
    if kind == "basegrp": return _GRP.get(sym[:3],6)
    if kind == "quotegrp": return _GRP.get(sym[3:],6)
    if kind == "pairgrp": return _GRP.get(sym[:3],6)*7 + _GRP.get(sym[3:],6)
    if kind == "crossnew":
        return (0 if "USD" in sym and "JPY" in sym else 1 if "USD" in sym
                else 2 if "JPY" in sym else 3 if "CHF" in sym else 4)
    if kind == "alpha_dir": return (1 if sym[:3]<sym[3:] else 0)*2 + int(row.get("side01") or 0)
    if kind == "bloc_pos": return _GRP.get(sym[:3],6)*2 + (0 if pos is None or pos<0.5 else 1)
    if kind == "bloc_score": return _GRP.get(sym[3:],6)*2 + (1 if scb>=2 else 0)
    if kind == "bloc_ret": return _GRP.get(sym[:3],6)*2 + (1 if r16>0 else 0)
    if kind == "volfine":
        a=abs(r16); return (0 if a<10 else 1 if a<30 else 2 if a<60 else
                            3 if a<100 else 4 if a<160 else 5 if a<240 else 6)
    if kind == "retmagnew": return _mag(r16,(10,40,90,160))
    if kind == "sc_volnew": return scb*7 + _tok_val("d10_e_volfine",row,T,feat,m5h1,base)
    if kind == "pos_vol": return (0 if pos is None else min(4,int(pos*5)))*2 + (1 if abs(r16)>=70 else 0)
    if kind == "ret_vol": return (1 if r16>0 else 0)*3 + (0 if abs(r16)<40 else 1 if abs(r16)<120 else 2)
    if kind == "posdec": return 0 if pos is None else min(9,int(pos*10))
    if kind == "posextfine":
        return (0 if pos is None else 1 if pos<0.03 or pos>0.97 else
                2 if pos<0.1 or pos>0.9 else 3 if pos<0.25 or pos>0.75 else 4)
    if kind == "ret_posdec": return (0 if pos is None else min(9,int(pos*10)))*2 + (1 if r16>0 else 0)
    if kind == "scnew":
        return (4 if sc==float("inf") else 0 if sc is None or not math.isfinite(sc)
                else 1 if sc<0.88 else 2 if sc<0.95 else 3 if sc<0.995 else 4)
    if kind == "sc_posdec": return scb*5 + (0 if pos is None else min(4,int(pos*5)))
    if kind == "stretch":
        return 0 if pos is None else min(4,int(abs(pos-0.5)*10))
    if kind == "str_ret":
        s = 0 if pos is None else min(4,int(abs(pos-0.5)*10))
        return s*2 + (1 if r16>0 else 0)
    if kind == "str_sc":
        s = 0 if pos is None else min(4,int(abs(pos-0.5)*10))
        return s*2 + (1 if scb>=2 else 0)
    if kind == "dist_sign": return 0 if pos is None else 1 if pos<0.5 else 2
    if kind == "retmag_str":
        s = 0 if pos is None else min(2,int(abs(pos-0.5)*6))
        return s*3 + (0 if abs(r16)<40 else 1 if abs(r16)<120 else 2)
    if kind == "sc_str2": return scb*3 + (0 if pos is None else min(2,int(abs(pos-0.5)*6)))
    if kind == "midband": return 0 if pos is None else 1 if 0.4<=pos<=0.6 else 2 if 0.25<=pos<=0.75 else 3
    if kind == "bloc_h1": return _GRP.get(sym[:3],6)*3 + (_sgn(h1(112))+1)
    if kind == "alpha_m5": return (1 if sym[:3]<sym[3:] else 0)*3 + (_sgn(m5(135))+1)
    if kind == "cross_vote":
        v = sum(_sgn(m5(k)) for k in (45,135,405))
        return (0 if "USD" in sym else 1 if "JPY" in sym else 2)*3 + (0 if v<0 else 1 if v==0 else 2)
    if kind == "base_m5": return _GRP.get(sym[:3],6)*3 + (_sgn(m5(135))+1)
    if kind == "quote_h1": return _GRP.get(sym[3:],6)*3 + (_sgn(h1(112))+1)
    if kind == "pos_alpha": return (0 if pos is None else min(4,int(pos*5)))*2 + (1 if sym[:3]<sym[3:] else 0)
    if kind == "sc_cross": return scb*3 + (0 if "USD" in sym else 1 if "JPY" in sym else 2)
    if kind == "retshift": return _mag(r16,(15,55,110,190))
    if kind == "scshift":
        return (4 if sc==float("inf") else 0 if sc is None or not math.isfinite(sc)
                else 1 if sc<0.93 else 2 if sc<0.975 else 3 if sc<0.998 else 4)
    if kind == "pos5": return 0 if pos is None else min(4,int(pos*5))
    if kind == "pos_scshift":
        s = _tok_val("d10_k_scshift",row,T,feat,m5h1,base)
        return (0 if pos is None else min(4,int(pos*5)))*2 + (1 if s>=3 else 0)
    if kind == "ret_scshift":
        s = _tok_val("d10_k_scshift",row,T,feat,m5h1,base)
        return (1 if r16>0 else 0)*2 + (1 if s>=3 else 0)
    if kind == "volshift":
        a=abs(r16); return 0 if a<20 else 1 if a<55 else 2 if a<110 else 3 if a<190 else 4

    if kind == "basket_sign":
        return _sgn(_basket_ret(spec[1], sym, spec[2], spec[3], T, feat, m5h1))
    if kind == "basket_mag":
        return _mag(_basket_ret(spec[1], sym, spec[2], spec[3], T, feat, m5h1))
    if kind == "basket_vote":
        return sum(_sgn(_basket_ret(spec[1], sym, k, spec[3], T, feat, m5h1))
                   for k in spec[2]) + len(spec[2])
    if kind == "basket_rel_sign" or kind == "basket_rel_mag":
        f = feat if spec[3] == "m5" else m5h1
        own = f._ret(sym, T, spec[2]) if f is not None else None
        bas = _basket_ret(spec[1], sym, spec[2], spec[3], T, feat, m5h1)
        d = None if own is None or bas is None else own - bas
        return _sgn(d) if kind == "basket_rel_sign" else _mag(d)
    if kind == "basket_spread":
        a = _basket_ret("BASE", sym, spec[1], spec[2], T, feat, m5h1)
        b = _basket_ret("QUOTE", sym, spec[1], spec[2], T, feat, m5h1)
        return 0 if a is None or b is None else _sgn(a - b)
    if kind == "rel_vote":
        f = feat if spec[2] == "m5" else m5h1; tot = 0
        for k in spec[1]:
            own = f._ret(sym, T, k) if f is not None else None
            bas = _basket_ret("BASE", sym, k, spec[2], T, feat, m5h1)
            tot += _sgn(None if own is None or bas is None else own - bas)
        return tot + len(spec[1])
    if kind == "rel_seg":
        d = _seg_ret(spec[1], spec[2], spec[3], sym, T, feat, m5h1)
        f = feat if spec[3] == "m5" else m5h1
        ba = _basket_ret("BASE", sym, spec[1], spec[3], T, feat, m5h1)
        bb = _basket_ret("BASE", sym, spec[2], spec[3], T, feat, m5h1)
        return 0 if d is None or ba is None or bb is None else _sgn(d - (bb - ba))
    if kind == "seg_sign":
        return _sgn(_seg_ret(spec[1], spec[2], spec[3], sym, T, feat, m5h1))
    if kind == "seg_mag":
        return _mag(_seg_ret(spec[1], spec[2], spec[3], sym, T, feat, m5h1))
    if kind == "seg_pat":
        pts = spec[1]; v = 0
        for i in range(len(pts) - 1):
            v = v * 2 + (1 if (_seg_ret(pts[i], pts[i+1], spec[2], sym, T, feat, m5h1) or 0) > 0 else 0)
        return v
    if kind == "seg_accel":
        a, b, c = spec[1]
        s1 = _seg_ret(a, b, spec[2], sym, T, feat, m5h1)
        s2 = _seg_ret(b, c, spec[2], sym, T, feat, m5h1)
        if s1 is None or s2 is None: return 0
        return _sgn(s1 / max(1, b - a) - s2 / max(1, c - b))
    if kind == "seg_max":
        pts = spec[1]
        segs = [(_seg_ret(pts[i], pts[i+1], spec[2], sym, T, feat, m5h1) or 0.0)
                for i in range(len(pts) - 1)]
        if spec[3] == "abs": return max(range(len(segs)), key=lambda i: abs(segs[i]))
        if spec[3] == "min": return min(range(len(segs)), key=lambda i: segs[i])
        return max(range(len(segs)), key=lambda i: segs[i])
    if kind == "seg_order":
        pts = spec[1]
        segs = [(_seg_ret(pts[i], pts[i+1], spec[2], sym, T, feat, m5h1) or 0.0)
                for i in range(len(pts) - 1)]
        return sum(1 for i in range(len(segs)) for j in range(len(segs))
                   if i < j and segs[i] > segs[j])
    if kind == "seg_range":
        pts = spec[1]
        segs = [(_seg_ret(pts[i], pts[i+1], spec[2], sym, T, feat, m5h1) or 0.0)
                for i in range(len(pts) - 1)]
        r = max(segs) - min(segs)
        return 0 if r < 40 else 1 if r < 100 else 2 if r < 200 else 3
    if kind == "seg_lastfirst":
        pts = spec[1]
        s1 = _seg_ret(pts[0], pts[1], spec[2], sym, T, feat, m5h1)
        s2 = _seg_ret(pts[-2], pts[-1], spec[2], sym, T, feat, m5h1)
        return 0 if s1 is None or s2 is None else _sgn(s2 - s1)
    if kind == "volnorm":
        f = feat if spec[2] == "m5" else m5h1
        r = f._ret(sym, T, spec[1]) if f is not None else None
        return _mag(None if r is None else r / (spec[1] ** 0.5), (2, 5, 10, 18))
    if kind == "seg_vol":
        d = _seg_ret(spec[1], spec[2], spec[3], sym, T, feat, m5h1)
        if d is None: return 0
        v = abs(d) / ((spec[2] - spec[1]) ** 0.5)
        return 0 if v < 2 else 1 if v < 5 else 2 if v < 10 else 3
    if kind == "vn_ratio":
        f = feat if spec[3] == "m5" else m5h1
        a = f._ret(sym, T, spec[1]) if f is not None else None
        b = f._ret(sym, T, spec[2]) if f is not None else None
        if a is None or b is None: return 4
        return _ratio(a / (spec[1] ** 0.5), b / (spec[2] ** 0.5))
    if kind == "mag_th":
        f = feat if spec[2] == "m5" else m5h1
        return _mag(f._ret(sym, T, spec[1]) if f is not None else None, spec[3])
    if kind == "ret16_th": return _mag(r16, spec[1])
    if kind == "vol_th":
        a, b, c, d = spec[1]; v = abs(r16)
        return 0 if v < a else 1 if v < b else 2 if v < c else 3 if v < d else 4
    if kind == "score_th":
        a, b, c = spec[1]
        return (3 if sc == float("inf") else 0 if sc is None or not math.isfinite(sc)
                else 1 if sc < a else 2 if sc < b else 3 if sc < c else 4)
    if kind == "pos_th":
        if pos is None: return 0
        return sum(1 for t in spec[1] if pos >= t)
    if kind == "fibdist":
        if pos is None: return 0
        d = min(abs(pos - 0.382), abs(pos - 0.618))
        return 0 if d < 0.05 else 1 if d < 0.12 else 2 if d < 0.22 else 3
    if kind == "pos_score":
        return (0 if pos is None else min(4, int(pos * 5))) * 2 + (1 if scb >= 3 else 0)
    if kind == "score_digit":
        return 9 if sc == float("inf") else 0 if sc is None or not math.isfinite(sc) else int(sc * 1000) % 10
    if kind == "ret_pos_prod":
        return _mag(r16 * (0.0 if pos is None else pos - 0.5), (5, 20, 50, 100))
    if kind == "score_ret": return scb * 2 + (1 if r16 > 0 else 0)
    if kind == "pos_cubic":
        return 0 if pos is None else min(4, int((pos ** 3) * 5))
    if kind == "pos_ret_quad":
        return ((0 if pos is None else min(4, int(pos * 5))) * 4
                + (1 if r16 > 0 else 0) * 2 + (1 if abs(r16) >= 70 else 0))
    if kind == "score_pos_prod":
        v = (0.0 if pos is None else pos) * (1.0 if sc == float("inf") or sc is None
             or not math.isfinite(sc) else sc)
        return 0 if v < 0.2 else 1 if v < 0.45 else 2 if v < 0.7 else 3
    if kind == "px_frac": return int(abs(row.get("entry_px") or 0) * 100000) % 10
    if kind == "px_firstlast":
        d = str(abs(pip)); return int(d[0]) * 3 + (int(d[-1]) % 3)
    if kind == "px_band":
        e = row.get("entry_px") or 0
        return 0 if e < 0.8 else 1 if e < 1.0 else 2 if e < 1.3 else 3 if e < 2 else 4
    if kind == "px_sqrtmod": return int((abs(pip) ** 0.5) * 10) % spec[1]
    if kind == "px_revmod": return int(str(abs(pip))[::-1] or 0) % spec[1]
    if kind == "px_digpat":
        d = [int(c) for c in str(abs(pip))]
        return 0 if d == sorted(d) else 1 if d == sorted(d, reverse=True) else 2
    if kind == "px_lastdig": return abs(pip) % 10
    if kind == "px_middig":
        d = str(abs(pip)); return int(d[len(d)//2])
    if kind == "px_logband":
        e = row.get("entry_px") or 0
        return 0 if e <= 0 else min(5, int(abs(math.log10(e)) * 4))
    if kind == "px_pip100": return (abs(pip) % 100) // 20
    if kind == "px_rounddist":
        d = min(abs(pip) % 100, 100 - (abs(pip) % 100), abs((abs(pip) % 100) - 50))
        return 0 if d < 5 else 1 if d < 15 else 2 if d < 25 else 3
    if kind == "cal_xmas":
        d = 25 - dom
        return 0 if d > 10 else 1 if d > 3 else 2 if d >= 0 else 3 if d >= -3 else 4
    if kind == "cal_solstice":
        d = dom - 21
        return 0 if d < -10 else 1 if d < -3 else 2 if d <= 3 else 3
    if kind == "cal_doy_mod":
        return _dt.datetime.utcfromtimestamp(int(T)).timetuple().tm_yday % spec[1]
    if kind == "cal_domwd": return (dom + wd) % spec[1]
    if kind == "cal_domwd_prod": return (dom * (wd + 1)) % spec[1]
    if kind == "cal_yr_digit": return sum(int(c) for c in str(day.year)) % 7
    if kind == "cal_domwd_parity": return (dom % 2) * 2 + (wd % 2)
    if kind == "cal_to31_mod": return (31 - dom) % spec[1]
    if kind == "cal_woy_mod": return day.isocalendar()[1] % spec[1]
    if kind == "cal_dom_sq": return (dom * dom) % spec[1]
    if kind == "parity":
        si = _ALLOWED20.index(sym) if sym in _ALLOWED20 else 0
        side = int(row.get("side01") or 0); mode = spec[1]
        if mode == "dom_wd": return (dom % 2) * 2 + (wd % 2)
        if mode == "dom_sym": return (dom % 2) * 2 + (si % 2)
        if mode == "wd_sym": return (wd % 2) * 2 + (si % 2)
        if mode == "dom_wd_sym": return (dom % 2) * 4 + (wd % 2) * 2 + (si % 2)
        if mode == "yr_dom": return (day.year % 2) * 2 + (dom % 2)
        if mode == "side_dom": return side * 2 + (dom % 2)
        if mode == "side_wd": return side * 2 + (wd % 2)
        if mode == "dom3_wd3": return (dom % 3) * 3 + (wd % 3)
    if kind == "symi_mod":
        si = _ALLOWED20.index(sym) if sym in _ALLOWED20 else 0
        return si % spec[1]
    if kind == "letter_mod":
        c = sym[:3] if spec[1] == "base" else sym[3:]
        return sum(ord(ch) for ch in c) % 9
    if kind == "inter":
        a = _spec_val(spec[1], row, T, feat, m5h1, base)
        b = _spec_val(spec[2], row, T, feat, m5h1, base)
        return (a + 4) * 16 + (b + 4)

    if kind.startswith("epoch") or kind in ("domendmod","daysinmonth","wdremaining",
            "lastweek","domendband","domendwd","bizremaining","firstweek",
            "wdoccurrence","monthphase"):
        import calendar as _cal
        eday = int(T)//86400; dim = _cal.monthrange(day.year, day.month)[1]
        dfe = dim - dom
        if kind == "epochmod": return eday % spec[1]
        if kind == "epochhourmod": return (int(T)//3600) % spec[1]
        if kind == "epochwd": return (eday + wd) % spec[1]
        if kind == "epochdom": return (eday + dom) % spec[1]
        if kind == "epochyr": return (eday + day.year) % spec[1]
        if kind == "epochmix": return (eday % 7) * 3 + (dom % 3)
        if kind == "domendmod": return dfe % spec[1]
        if kind == "daysinmonth": return dim - 28
        if kind == "wdremaining": return sum(1 for d in range(dom+1, dim+1)
            if _dt.date(day.year, day.month, d).weekday() == wd)
        if kind == "lastweek": return 1 if dfe < 7 else 0
        if kind == "firstweek": return 1 if dom <= 7 else 0
        if kind == "domendband": return 0 if dfe < 3 else 1 if dfe < 7 else 2 if dfe < 14 else 3
        if kind == "domendwd": return (dfe + wd) % spec[1]
        if kind == "bizremaining":
            n = sum(1 for d in range(dom+1, dim+1)
                    if _dt.date(day.year, day.month, d).weekday() < 5)
            return 0 if n < 3 else 1 if n < 7 else 2 if n < 12 else 3
        if kind == "wdoccurrence": return (dom - 1)//7
        if kind == "monthphase": return min(4, dom * 5 // (dim + 1))
    if kind in ("upfrac","runlen","signchg","updiff"):
        f = feat if spec[1] == "m5" else m5h1
        bars = (getattr(f, "m5", None) or getattr(f, "h1", None)) if f is not None else None
        if not bars or sym not in bars: return 0
        ts, _o, _h, _l, c = bars[sym]
        import numpy as _np
        ip = int(_np.searchsorted(ts, T, side="right")) - 1
        def _up(k):
            if ip < k: return None
            d = _np.diff(c[ip-k:ip+1].astype(float))
            return float((d > 0).mean()) if len(d) else None
        if kind == "upfrac":
            u = _up(spec[2]); return 0 if u is None else min(4, int(u * 5))
        if kind == "updiff":
            a, b = _up(spec[1]), _up(spec[2])
            if a is None or b is None: return 0
            d = a - b
            return 0 if d < -0.15 else 1 if d < -0.05 else 2 if d < 0.05 else 3 if d < 0.15 else 4
        if ip < 2: return 0
        d = _np.diff(c[max(0, ip-300):ip+1].astype(float))
        if kind == "runlen":
            if len(d) == 0 or d[-1] == 0: return 0
            sgn = 1 if d[-1] > 0 else -1; n = 0
            for v in d[::-1]:
                if (v > 0) == (sgn > 0) and v != 0: n += 1
                else: break
            return sgn * min(4, n)
        k = spec[2]; dd = d[-k:] if len(d) >= k else d
        if len(dd) < 2: return 0
        ch = int((_np.sign(dd[1:]) != _np.sign(dd[:-1])).sum())
        frac = ch / max(1, len(dd) - 1)
        return 0 if frac < 0.35 else 1 if frac < 0.45 else 2 if frac < 0.55 else 3
    if kind in ("rankret","rankchg","rankext","rank_sc","rank_pos","rank_dir"):
        f = feat if (len(spec) > 1 and spec[1] == "m5") else m5h1
        def _rank(k):
            own = f._ret(sym, T, k) if f is not None else None
            if own is None: return None
            vals = [f._ret(s2, T, k) for s2 in _ALLOWED20]
            vals = [v for v in vals if v is not None]
            if not vals: return None
            return sum(1 for v in vals if v < own) / len(vals)
        if kind == "rankchg":
            a, b = _rank(spec[1]), _rank(spec[2])
            if a is None or b is None: return 0
            d = a - b
            return 0 if d < -0.3 else 1 if d < -0.1 else 2 if d < 0.1 else 3 if d < 0.3 else 4
        r = _rank(spec[2] if kind == "rankret" else spec[1])
        if r is None: return 0
        if kind == "rankret": return min(4, int(r * 5))
        if kind == "rankext": return 0 if r < 0.1 else 1 if r > 0.9 else 2 if r < 0.3 else 3 if r > 0.7 else 4
        if kind == "rank_sc": return min(4, int(r * 5)) * 2 + (1 if scb >= 2 else 0)
        if kind == "rank_pos": return min(4, int(r * 5)) * 2 + (0 if pos is None or pos < 0.5 else 1)
        if kind == "rank_dir": return min(4, int(r * 5)) * 2 + int(row.get("side01") or 0)
    if kind in ("betaratio","betadiff","betaext","agreeseg","agreediff"):
        def _beta(ccy, k, src):
            f = feat if src == "m5" else m5h1
            own = f._ret(sym, T, k) if f is not None else None
            bas = _basket_ret(ccy, sym, k, src, T, feat, m5h1)
            if own is None or bas is None or bas == 0: return None
            return own / bas
        if kind == "betaratio":
            b = _beta(spec[1], spec[2], spec[3])
            if b is None: return 0
            return (0 if b < -1 else 1 if b < -0.3 else 2 if b < 0 else
                    3 if b < 0.3 else 4 if b < 1 else 5 if b < 2 else 6)
        if kind == "betadiff":
            a, b = _beta("BASE", spec[1], "m5"), _beta("QUOTE", spec[1], "m5")
            if a is None or b is None: return 0
            return _sgn(a - b)
        if kind == "betaext":
            b = _beta("BASE", spec[1], "m5")
            return 0 if b is None else 1 if abs(b) > 2 else 2 if b < 0 else 3
        def _agr(ccy, pts, src):
            n = 0
            for i in range(len(pts) - 1):
                own = _seg_ret(pts[i], pts[i+1], src, sym, T, feat, m5h1)
                ba = _basket_ret(ccy, sym, pts[i], src, T, feat, m5h1)
                bb = _basket_ret(ccy, sym, pts[i+1], src, T, feat, m5h1)
                if own is None or ba is None or bb is None: continue
                if _sgn(own) == _sgn(bb - ba) and own != 0: n += 1
            return n
        if kind == "agreeseg": return _agr(spec[1], spec[2], spec[3])
        return _agr("BASE", (12,60,180,540), "m5") - _agr("USD", (12,60,180,540), "m5") + 3
    if kind in ("volratio","volshape","segvolratio","volratio_ret","volratio_pos","volmax","volmin"):
        def _vr(a, b, src):
            f = feat if src == "m5" else m5h1
            ra = f._ret(sym, T, a) if f is not None else None
            rb = f._ret(sym, T, b) if f is not None else None
            if ra is None or rb is None or rb == 0: return None
            return abs(ra) / abs(rb)
        def _vrb(v):
            return 0 if v is None else 1 if v < 0.25 else 2 if v < 0.5 else 3 if v < 1 else 4 if v < 2 else 5
        if kind == "volratio": return _vrb(_vr(spec[1], spec[2], spec[3]))
        if kind == "segvolratio":
            s1 = _seg_ret(spec[1], spec[2], spec[4], sym, T, feat, m5h1)
            s2 = _seg_ret(spec[2], spec[3], spec[4], sym, T, feat, m5h1)
            if s1 is None or s2 is None or s2 == 0: return 0
            return _vrb(abs(s1) / abs(s2))
        if kind == "volshape":
            pts = spec[1]
            vs = [_vr(pts[i], pts[i+1], spec[2]) for i in range(len(pts)-1)]
            return sum(1 for v in vs if v is not None and v > 0.5)
        if kind in ("volmax","volmin"):
            f = feat if spec[2] == "m5" else m5h1
            vals = [abs(f._ret(sym, T, k) or 0.0) / (k ** 0.5) for k in spec[1]]
            return (max if kind == "volmax" else min)(range(len(vals)), key=lambda i: vals[i])
        v = _vrb(_vr(spec[1], spec[1] * 4, "m5"))
        if kind == "volratio_ret": return v * 2 + (1 if r16 > 0 else 0)
        return v * 2 + (0 if pos is None or pos < 0.5 else 1)
    if kind in ("efficiency","zratio","eff_sign","eff_pos","pathshare","effchg","zext","segmaxshare"):
        def _eff(k, src):
            pts = [k // 8, k // 4, k // 2, k]
            segs = [_seg_ret(pts[i], pts[i+1], src, sym, T, feat, m5h1) for i in range(3)]
            f = feat if src == "m5" else m5h1
            tot = f._ret(sym, T, k) if f is not None else None
            if tot is None or any(s is None for s in segs): return None
            den = sum(abs(s) for s in segs) + abs(_seg_ret(0, pts[0], src, sym, T, feat, m5h1) or 0.0)
            return abs(tot) / den if den else None
        def _effb(v):
            return 0 if v is None else 1 if v < 0.2 else 2 if v < 0.4 else 3 if v < 0.6 else 4 if v < 0.8 else 5
        if kind == "efficiency": return _effb(_eff(spec[1], spec[2]))
        if kind == "effchg":
            a, b = _eff(spec[1], "m5"), _eff(spec[2], "m5")
            if a is None or b is None: return 0
            return _sgn(a - b)
        if kind == "eff_sign":
            f = feat; r = f._ret(sym, T, spec[1]) if f is not None else None
            return _effb(_eff(spec[1], "m5")) * 2 + (1 if (r or 0) > 0 else 0)
        if kind == "eff_pos":
            return _effb(_eff(spec[1], "m5")) * 2 + (0 if pos is None or pos < 0.5 else 1)
        if kind in ("pathshare","segmaxshare"):
            pts = spec[1]
            segs = [abs(_seg_ret(pts[i], pts[i+1], spec[2], sym, T, feat, m5h1) or 0.0)
                    for i in range(len(pts)-1)]
            tot = sum(segs)
            if not tot: return 0
            share = max(segs) / tot
            return 0 if share < 0.4 else 1 if share < 0.55 else 2 if share < 0.7 else 3
        f = feat if (len(spec) < 4 or spec[3] == "m5") else m5h1
        ra = f._ret(sym, T, spec[1]) if f is not None else None
        rb = f._ret(sym, T, spec[2]) if f is not None else None
        if ra is None or rb is None or rb == 0: return 0
        z = ra / abs(rb)
        if kind == "zext": return 0 if abs(z) < 0.25 else 1 if z > 0.75 else 2 if z < -0.75 else 3
        return (0 if z < -0.75 else 1 if z < -0.35 else 2 if z < 0 else
                3 if z < 0.35 else 4 if z < 0.75 else 5)
    if kind in ("ccyrank","ccyrankdiff","ccyrankchg","ccyrankext","ccyrank_sc"):
        _CCYS = ["AUD","CAD","CHF","EUR","GBP","JPY","NZD","USD"]
        def _cr(ccy, k, src):
            if ccy == "BASE": ccy = sym[:3]
            if ccy == "QUOTE": ccy = sym[3:]
            vals = {c: _basket_ret(c, sym, k, src, T, feat, m5h1) for c in _CCYS}
            own = vals.get(ccy)
            vv = [v for v in vals.values() if v is not None]
            if own is None or not vv: return None
            return sum(1 for v in vv if v < own) / len(vv)
        if kind == "ccyrankdiff":
            a, b = _cr("BASE", spec[1], spec[2]), _cr("QUOTE", spec[1], spec[2])
            if a is None or b is None: return 0
            d = a - b
            return 0 if d < -0.4 else 1 if d < -0.15 else 2 if d < 0.15 else 3 if d < 0.4 else 4
        if kind == "ccyrankchg":
            a, b = _cr("BASE", spec[1], "m5"), _cr("BASE", spec[2], "m5")
            if a is None or b is None: return 0
            return _sgn(a - b)
        r = _cr(spec[1] if kind in ("ccyrank",) else "BASE",
                spec[2] if kind == "ccyrank" else spec[1],
                spec[3] if kind == "ccyrank" else "m5")
        if r is None: return 0
        if kind == "ccyrank": return min(4, int(r * 5))
        if kind == "ccyrankext": return 0 if r < 0.15 else 1 if r > 0.85 else 2
        return min(4, int(r * 5)) * 2 + (1 if scb >= 2 else 0)
    if kind in ("breakout","bo_pos","bo_sc","bo_ret","quad3","posdist","posdist_sc","ext_ret","ext_rank","mid_ret"):
        if pos is None: return 0
        if kind == "breakout":
            th = spec[1]
            return (0 if pos > th and r16 > 0 else 1 if pos > th else
                    2 if pos < 1 - th and r16 < 0 else 3 if pos < 1 - th else 4)
        if kind == "bo_pos":
            r = m5(spec[1])
            return (0 if pos > 0.85 else 1 if pos < 0.15 else 2) * 2 + (1 if (r or 0) > 0 else 0)
        if kind == "bo_sc":
            return (0 if pos > 0.85 else 1 if pos < 0.15 else 2) * 2 + (1 if scb >= 3 else 0)
        if kind == "bo_ret":
            return (0 if pos > 0.85 else 1 if pos < 0.15 else 2) * 2 + (1 if r16 > 0 else 0)
        if kind == "quad3":
            pb = 0 if pos < 0.33 else 1 if pos < 0.67 else 2
            rb = 0 if r16 < -40 else 1 if r16 < 40 else 2
            return pb * 3 + rb
        if kind in ("posdist","posdist_sc"):
            d = min(pos, 1 - pos)
            b = 0 if d < 0.05 else 1 if d < 0.15 else 2 if d < 0.3 else 3
            return b if kind == "posdist" else b * 2 + (1 if scb >= 2 else 0)
        r = m5(spec[1])
        if kind == "ext_ret":
            return (1 if pos > 0.9 and (r or 0) > 0 else 2 if pos < 0.1 and (r or 0) < 0
                    else 3 if pos > 0.9 or pos < 0.1 else 0)
        if kind == "mid_ret":
            return (1 if 0.4 < pos < 0.6 and (r or 0) > 0 else
                    2 if 0.4 < pos < 0.6 else 0)
        # ext_rank: pos extreme x own ret sign vs basket
        bas = _basket_ret("BASE", sym, spec[1], "m5", T, feat, m5h1)
        return (0 if pos <= 0.9 and pos >= 0.1 else
                1 if _sgn(r) == _sgn(bas) else 2)
    if kind.startswith("pxadj"):
        e = row.get("entry_px") or 0
        scale = 100 if "JPY" in sym else 10000
        apip = int(round(e * scale))
        if kind == "pxadjmod": return apip % spec[1]
        if kind == "pxadjdig": return sum(int(c) for c in str(abs(apip))) % spec[1]
        if kind == "pxadjlast2": return (abs(apip) % 100) % spec[1]
        if kind == "pxadjfrac": return int(abs(e) * scale * 10) % 10
        if kind == "pxadjband":
            return 0 if e < 0.8 else 1 if e < 1.0 else 2 if e < 1.3 else 3 if e < 2 else 4 if e < 100 else 5
        if kind == "pxadjrev": return int(str(abs(apip))[::-1] or 0) % spec[1]
        if kind == "pxadjsqrt": return int((abs(apip) ** 0.5) * 10) % spec[1]
        if kind == "pxadjround":
            d = min(abs(apip) % 100, 100 - (abs(apip) % 100), abs((abs(apip) % 100) - 50))
            return 0 if d < 5 else 1 if d < 15 else 2 if d < 25 else 3
        if kind == "pxadjfirst":
            d = str(abs(apip)); return int(d[0]) % 5
    raise KeyError(kind)

def ext_cell_vals_dec10(row, T, feat=None, m5h1=None):
    return O30.ext_cell_vals_z30(row, T, feat=feat, m5h1=m5h1)

def ext_cell_key_dec10(row, T, family, feat=None, m5h1=None):
    base = None
    out = []
    for f in family:
        if f in _SPECS:
            if base is None: base = {}
            out.append(_tok_val(f, row, T, feat, m5h1, base))
        else:
            if base is None or f not in base:
                base = O30.ext_cell_vals_z30(row, T, feat=feat, m5h1=m5h1)
            out.append(base[f])
    return tuple(out)

class LossCellOverlayDec10(O30.LossCellOverlayZ30):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key_dec10(row, T, self.family, feat=self.feat, m5h1=self.m5h1) not in self.cells:
            return best_i
        rows_idx = [(r["sym"], r["side01"]) for r in cands]; prev = walker.prev_pick
        if self.action == "flip":
            alt = (row["sym"], 1 - row["side01"])
            if alt in rows_idx and alt != prev: self.fired += 1; return rows_idx.index(alt)
        nb = ENG._redeal_target(rows_idx, order, best_i, prev, skip=0)
        if nb != best_i: self.fired += 1
        return nb

def mine_loss_cells_dec10(records, family, min_n=2, min_losses=2, max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict; agg = defaultdict(lambda: [0,0])
    for r in records:
        if r.get("net") is None: continue
        k = ext_cell_key_dec10(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0: agg[k][1] += 1
    return [(k,n,w) for k,(n,w) in sorted(agg.items(), key=lambda kv: str(kv[0]))
            if n>=min_n and (n-w)>=min_losses and (w/n)<=max_win_pct]

class FixedAltOverlayDec10(O30.FixedAltOverlayZ30):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key_dec10(row, T, self.family, feat=self.feat, m5h1=self.m5h1) not in self.cells:
            return best_i
        side01 = row["side01"] if self.dir_mode == "same" else 1 - row["side01"]
        for i,c in enumerate(cands):
            if c["sym"] == self.alt and c["side01"] == side01:
                if i != best_i: self.fired += 1
                return i
        return best_i
