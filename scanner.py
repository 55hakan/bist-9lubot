import os
import re
import sys
import time
import sqlite3
import traceback
import warnings
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import requests as req
import yfinance as yf

warnings.filterwarnings("ignore")

# ======================================================================
# ⚙️ GENEL AYARLAR VE GÜVENLİ SABİTLER
# ======================================================================
BOT_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = os.environ.get("CHAT_ID", "")
TELEGRAM_CHAT_IDS = [CHAT_ID] if CHAT_ID else []
SELECTED_STRATEGY = os.environ.get("SELECTED_STRATEGY", "Hepsi")

BATCH_SIZE = 50
DELAY_BETWEEN_BATCHES = 2
DB_PATH = "bot_signals.db"
GECMIS_DOSYASI = "gecmis.md"
HATIRLATMA_GUN_ESIGI = 14

BIST_TICKERS = [
    "AEFES","AGHOL","AKBNK","AKSA","AKSEN","ALARK","ALFAS","ALTNY",
    "ANSGR","ARCLK","ASELS","ASTOR","AVPGY","BALSU","BERA","BIMAS",
    "BINHO","BRSAN","BRYAT","BSOKE","BTCIM","CANTE","CCOLA","CIMSA",
    "CLEBI","CWENE","DOAS","DOHOL","DSTKF","EFOR","EGEEN","EKGYO",
    "ENERY","ENJSA","ENKAI","EREGL","EUPWR","FENER","FROTO","GARAN",
    "GENIL","GESAN","GLRMK","GRSEL","GRTHO","GSRAY","GUBRF","HALKB",
    "HEKTS","IEYHO","TRENJ","ISCTR","ISMEN","KCAER","KCHOL","KONTR",
    "TRMET","TRALT","KRDMD","KTLEV","KUYAS","LMKDC","MAGEN","MAVI",
    "MGROS","MIATK","MPARK","OBAMS","ODAS","OTKAR","OYAKC","PASEU",
    "PETKM","PGSUS","RALYH","REEDR","SAHOL","SASA","SISE","SKBNK",
    "SMRTG","SOKM","TABGD","TAVHL","TCELL","THYAO","TKFEN","TOASO",
    "TSKB","TTKOM","TTRAK","TUPRS","TUREX","TURSG","ULKER","VAKBN",
    "VESTL","YEOTK","YKBNK","ZOREN","A1CAP","A1YEN","ACSEL","ADEL",
    "ADESE","ADGYO","AFYON","AGESA","AGROT","AGYO","AHGAZ","AHSGY",
    "AKCNS","AKENR","AKFGY","AKFIS","AKFYE","AKGRT","AKMGY","AKSGY",
    "AKSUE","AKYHO","ALBRK","ALCAR","ALCTL","ALGYO","ALKA","ALKIM",
    "ALKLC","ALVES","ANELE","ANGEN","ANHYT","ARASE","ARDYZ","ARENA",
    "ARMGD","ARSAN","ARTMS","ARZUM","ASGYO","ASUZU","ATAGY","ATAKP",
    "ATATP","ATEKS","ATLAS","ATSYH","AVGYO","AVHOL","AVOD","AVTUR",
    "AYCES","AYDEM","AYEN","AYES","AYGAZ","AZTEK","BAGFS","BAHKM",
    "BAKAB","BALAT","BANVT","BARMA","BASCM","BASGZ","BAYRK","BEGYO",
    "BESLR","BEYAZ","BFREN","BIENY","BIGCH","BIGEN","BINBN","BIOEN",
    "BIZIM","BJKAS","BLCYT","BMSCH","BMSTL","BNTAS","BOBET","BORLS",
    "BORSK","BOSSA","BRISA","BRKO","BRKSN","BRKVY","BRLSM","BRMEN",
    "BUCIM","BULGS","BURCE","BURVA","BVSAN","BYDNR","CASA","CATES",
    "CELHA","CEMAS","CEMTS","CEMZY","CEOEM","CGCAM","CMBTN","CMENT",
    "CONSE","COSMO","CRDFA","CRFSA","CUSAN","CVKMD","TRHOL","DAGI",
    "DAPGM","DARDL","DCTTR","DENGE","DERHL","DERIM","DESA","DESPC",
    "DEVA","DGATE","DGGYO","DGNMO","DIRIT","DITAS","DMRGD","DMSAS",
    "DNISI","BIGTK","DOCO","DOFER","DOGUB","DOKTA","DURDO","DURKN",
    "DYOBY","DZGYO","EBEBK","ECILC","ECZYT","EDATA","EDIP","EGEGY",
    "EGEPO","EGGUB","EGPRO","EGSER","EKIZ","EKOS","EKSUN","ELITE",
    "EMKEL","EMNIS","ENDAE","ENSRI","ENTRA","EPLAS","ERBOS","ERCB",
    "ERSU","ESCAR","ESCOM","ESEN","ETILR","ETYAT","EUHOL","EUKYO",
    "EUREN","EUYO","EYGYO","FADE","FLAP","FMIZP","FONET","FORMT",
    "FORTE","FRIGO","FZLGY","GARFA","GEDIK","GEDZA","GENTS","GEREL",
    "GIPTA","GLBMD","GLCVY","GLRYH","GLYHO","GMTAS","GOKNR","GOLTS",
    "GOODY","GOZDE","GRNYO","GSDDE","GSDHO","GUNDG","GWIND","GZNMI",
    "HATEK","HATSN","HDFGS","HEDEF","HKTM","HLGYO","HOROZ","HRKET",
    "HTTBT","HUBVC","HUNER","HURGZ","ICBCT","ICUGS","IDGYO","IHAAS",
    "IHEVA","IHGZT","IHLAS","IHLGM","IHYAY","IMASM","INDES","INFO",
    "INGRM","INTEK","INTEM","INVEO","INVES","ISATR","ISBIR","ISBTR",
    "ISDMR","ISFIN","ISGSY","ISGYO","ISKPL","ISKUR","ISSEN","ISYAT",
    "IZENR","IZFAS","IZINV","IZMDC","JANTS","KAPLM","KAREL","KARSN",
    "KARTN","KATMR","KAYSE","KBORU","KENT","KERVN","KFEIN","KGYO",
    "KIMMR","KLGYO","KLKIM","KLMSN","KLNMA","KLRHO","KLSER","KLSYN",
    "KLYPV","KMPUR","KNFRT","KOCMT","KONKA","KONYA","KOPOL","KORDS",
    "KOTON","KRDMA","KRDMB","KRGYO","KRONT","KRPLS","KRSTL",
    "KRVGD","KSTUR","KTSKR","KUTPO","KUVVA","KZBGY","KZGYO","LIDER",
    "LIDFA","LILAK","LINK","LKMNH","LOGO","LRSHO","LUKSK","LYDHO",
    "LYDYE","MAALT","MACKO","MAKIM","MAKTK","MANAS","MARBL","MARTI",
    "MEDTR","MEGAP","MEGMT","MEKAG","MEPET","MERCN","MERIT","MERKO",
    "METRO","MHRGY","MMCAS","MNDRS","MNDTR","MOBTL","MOGAN","MOPAS",
    "MRGYO","MRSHL","MSGYO","MTRKS","MTRYO","MZHLD","NATEN","NETAS",
    "NIBAS","NTGAZ","NTHOL","NUGYO","NUHCM","OBASE","ODINE","OFSYM",
    "ONCSM","ONRYT","OPK30","OPX30","ORCAY","ORGE","ORMA","OSMEN",
    "OSTIM","OTTO","OYAYO","OYLUM","OYYAT","OZATD","OZGYO","OZKGY",
    "OZRDN","OZSUB","OZYSR","PAGYO","PAMEL","PAPIL","PARSN","PATEK",
    "PCILT","PEKGY","PENGD","PENTA","PETUN","PINSU","PKART","PKENT",
    "PLTUR","PNLSN","PNSUT","POLHO","POLTK","PRDGS","PRKAB","PRKME",
    "PRZMA","PSDTC","PSGYO","QNBFK","QNBTR","QTEMZ","QUAGR","RAYSG",
    "RGYAS","RNPOL","RODRG","RTALB","RUBNS","RUZYE","RYGYO","RYSAS",
    "SAFKR","SAMAT","SANEL","SANFM","SANKO","SARKY","SAYAS","SDTTR",
    "SEGMN","SEGYO","SEKFK","SEKUR","SELEC","SELVA","SERNT","SEYKM",
    "SILVR","SKTAS","SKYLP","SKYMD","SMART","SMRVA","SNGYO","SNICA",
    "GATEG","SNPAM","SODSN","SOKE","SONME","SRVGY","SUMAS","SUNTK",
    "SURGY","SUWEN","TARKM","TATEN","TATGD","TBORG","TCKRC","TDGYO",
    "TEHOL","TEKTU","TERA","TEZOL","TGSAS","TKNSA","TLMAN","TMPOL",
    "TMSN","TNZTP","TRCAS","TRGYO","TRILC","TSGYO","TSPOR","TUCLK",
    "TUKAS","TURGG","UFUK","ULAS","ULUFA","ULUSE","ULUUN","UNLU",
    "USAK","USDTR","VAKFN","VAKKO","VANGD","VBTYZ","VERTU","VERUS",
    "VESBE","VKFYO","VKGYO","VKING","VRGYO","VSNMD","YAPRK","YATAS",
    "YAYLA","YBTAS","YESIL","YGGYO","YIGIT","YKSLN","YONGA","YUNSA",
    "YYAPI","YYLGD","ZEDUR","ZRGYO"
]
BIST_STOCK_LIST = [f"{t}.IS" for t in BIST_TICKERS]

# ======================================================================
# 🗄️ SQLITE TEKRAR ÖNLEME (HAFIZA) YÖNETİCİSİ
# ======================================================================
def get_db_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sent_signals (
            ticker TEXT,
            strategy TEXT,
            signal_date TEXT,
            PRIMARY KEY (ticker, strategy, signal_date)
        )
    """)
    conn.commit()
    return conn

def signal_already_sent(conn, ticker: str, strategy: str) -> bool:
    today = pd.Timestamp.now().strftime("%Y-%m-%d")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 1 FROM sent_signals
        WHERE ticker = ? AND strategy = ? AND signal_date = ?
    """, (ticker, strategy, today))
    return cursor.fetchone() is not None

def mark_signal_sent(conn, ticker: str, strategy: str):
    today = pd.Timestamp.now().strftime("%Y-%m-%d")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR IGNORE INTO sent_signals (ticker, strategy, signal_date)
        VALUES (?, ?, ?)
    """, (ticker, strategy, today))
    conn.commit()

# ======================================================================
# 📚 GECMIS.MD HAFIZA VE SON 14 GÜN HATIRLATMA YÖNETİCİSİ
# ======================================================================
def gecmis_dosyasini_hazirla(path: str = GECMIS_DOSYASI):
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write("# 📊 BIST Sinyal Geçmişi (Son 14 Gün Hafızası)\n\n")
            f.write("| Tarih | Hisse | Strateji | Fiyat (TL) |\n")
            f.write("| :--- | :--- | :--- | ---: |\n")

def gecmis_kayitlari_oku(path: str = GECMIS_DOSYASI) -> list[dict]:
    gecmis_dosyasini_hazirla(path)
    kayitlar = []
    satir_deseni = re.compile(
        r"^\|\s*(\d{4}-\d{2}-\d{2}(?:\s+\d{2}:\d{2})?)\s*\|\s*([A-Z0-9]+)\s*\|\s*(.+?)\s*\|\s*([0-9.,]+)\s*\|$"
    )
    with open(path, "r", encoding="utf-8") as f:
        for satir in f:
            m = satir_deseni.match(satir.strip())
            if not m:
                continue
            tarih_str, ticker, strateji, fiyat_str = m.groups()
            try:
                dt = datetime.strptime(tarih_str, "%Y-%m-%d %H:%M")
            except ValueError:
                dt = datetime.strptime(tarih_str, "%Y-%m-%d")
            try:
                fiyat = float(fiyat_str.replace(".", "").replace(",", "."))
            except ValueError:
                fiyat = 0.0
            kayitlar.append({
                "tarih_str": tarih_str,
                "dt": dt,
                "ticker": ticker.strip().upper(),
                "strateji": strateji.strip(),
                "fiyat": fiyat,
            })
    return kayitlar

def farkli_strateji_hatirlatmasi_bul(
    ticker: str,
    yeni_strateji: str,
    gun_esigi: int = HATIRLATMA_GUN_ESIGI,
    path: str = GECMIS_DOSYASI,
) -> list[dict]:
    kayitlar = gecmis_kayitlari_oku(path)
    simdi = datetime.now()
    sinir = simdi - timedelta(days=gun_esigi)
    eslesmeler = []

    for k in kayitlar:
        if k["ticker"] == ticker.upper() and k["dt"] >= sinir:
            if k["strateji"].strip() != yeni_strateji.strip():
                gun_farki = max(0, (simdi.date() - k["dt"].date()).days)
                eslesmeler.append({
                    "tarih": k["tarih_str"],
                    "gun_once": gun_farki,
                    "strateji": k["strateji"],
                    "fiyat": k["fiyat"],
                })
    return eslesmeler

def gecmise_kaydet(ticker: str, strateji: str, fiyat: float, path: str = GECMIS_DOSYASI):
    gecmis_dosyasini_hazirla(path)
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M")
    yeni_satir = f"| {simdi} | {ticker.upper()} | {strateji} | {fiyat:.2f} |\n"
    with open(path, "a", encoding="utf-8") as f:
        f.write(yeni_satir)

# ======================================================================
# 📩 TELEGRAM GÖNDERİM FONKSİYONU (429 Flood Koruma Mekanizmalı)
# ======================================================================
def telegram_gonder(message: str):
    if not BOT_TOKEN or not TELEGRAM_CHAT_IDS or not TELEGRAM_CHAT_IDS[0]:
        print("⚠️ Telegram Token veya Chat ID eksik! Mesaj gönderilemedi.")
        return
    for cid in TELEGRAM_CHAT_IDS:
        if not cid:
            continue
        retries = 4
        for _ in range(retries):
            try:
                data = {
                    "chat_id": cid,
                    "text": message,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": True
                }
                resp = req.post(
                    f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                    data=data,
                    timeout=15
                )

                if resp.status_code == 200:
                    time.sleep(1.2)
                    break
                elif resp.status_code == 429:
                    try:
                        retry_after = int(resp.json().get("parameters", {}).get("retry_after", 5))
                    except Exception:
                        retry_after = 5
                    print(f"⚠️ Telegram 429 Flood Sınırı! {retry_after} saniye bekleniyor...")
                    time.sleep(retry_after + 1)
                else:
                    print(f"Telegram API Hatası ({resp.status_code}): {resp.text}")
                    break
            except Exception as e:
                print(f"Telegram Gönderim Hatası: {e}")
                time.sleep(2)

# ======================================================================
# 📊 MATEMATİKSEL İNDİKATÖR VE PRO HESAPLAMA MOTORU
# ======================================================================
def pine_rma(src: pd.Series, length: int) -> pd.Series:
    alpha = 1.0 / length
    return src.ewm(alpha=alpha, min_periods=length, adjust=False).mean()

def wma(series: pd.Series, period: int) -> pd.Series:
    weights = np.arange(1, period + 1, dtype=float)
    weight_sum = weights.sum()
    return series.rolling(period).apply(lambda x: np.dot(x, weights) / weight_sum, raw=True)

def calculate_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.where(delta > 0, 0.0).ewm(alpha=1.0 / period, adjust=False).mean()
    loss = (-delta.where(delta < 0, 0.0)).ewm(alpha=1.0 / period, adjust=False).mean()
    rs = gain / loss.replace(0.0, np.nan)
    rsi = 100.0 - (100.0 / (1.0 + rs))
    return rsi.fillna(50.0)

def calculate_mov40(series_close: pd.Series) -> pd.Series:
    rsi_val = calculate_rsi(series_close, 14)
    sma_rsi = rsi_val.rolling(window=3).mean().bfill().ffill()
    base = sma_rsi.ewm(span=2, adjust=False).mean()
    return base.ewm(span=40, adjust=False).mean()

def calculate_adx(df: pd.DataFrame, period: int = 14):
    try:
        if df is None or len(df) < (period * 2):
            return 20.0, "ZAYIF / YATAY ⚖️"
        high, low, close = df["High"], df["Low"], df["Close"]
        tr1 = high - low
        tr2 = (high - close.shift(1)).abs()
        tr3 = (low - close.shift(1)).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.ewm(alpha=1.0 / period, adjust=False).mean()

        plus_dm = high.diff()
        minus_dm = -low.diff()
        plus_dm = np.where((plus_dm > minus_dm) & (plus_dm > 0), plus_dm, 0.0)
        minus_dm = np.where((minus_dm > plus_dm) & (minus_dm > 0), minus_dm, 0.0)

        plus_di = 100.0 * pd.Series(plus_dm, index=df.index).ewm(alpha=1.0 / period, adjust=False).mean() / (atr + 1e-10)
        minus_di = 100.0 * pd.Series(minus_dm, index=df.index).ewm(alpha=1.0 / period, adjust=False).mean() / (atr + 1e-10)
        sum_di = (plus_di + minus_di).replace(0.0, 1e-10)
        dx = 100.0 * (plus_di - minus_di).abs() / sum_di
        adx = dx.ewm(alpha=1.0 / period, adjust=False).mean().iloc[-1]

        if pd.isna(adx):
            adx = 20.0
        status = "GÜÇLÜ TREND 🚀" if adx > 25 else "ZAYIF / YATAY ⚖️"
        return float(adx), status
    except Exception:
        return 20.0, "ZAYIF / YATAY ⚖️"

def calculate_mfi(df: pd.DataFrame, period: int = 14) -> float:
    try:
        if df is None or len(df) < period + 2:
            return 50.0
        hlc3 = (df["High"] + df["Low"] + df["Close"]) / 3.0
        raw_money_flow = hlc3 * df["Volume"]
        positive_flow = raw_money_flow.where(hlc3 > hlc3.shift(1), 0.0).rolling(window=period).sum()
        negative_flow = raw_money_flow.where(hlc3 < hlc3.shift(1), 0.0).rolling(window=period).sum()
        mfi = 100.0 - (100.0 / (1.0 + (positive_flow / (negative_flow + 1e-10))))
        val = mfi.iloc[-1]
        return float(val) if not pd.isna(val) else 50.0
    except Exception:
        return 50.0

def calculate_pro_metrics(df_target: pd.DataFrame, df_weekly: pd.DataFrame, df_daily: pd.DataFrame):
    try:
        if df_target is None or len(df_target) < 20:
            return None
        current_price = float(df_target["Close"].iloc[-1])

        if df_daily is not None and len(df_daily) >= 15:
            rsi_daily = float(calculate_rsi(df_daily["Close"], 14).iloc[-1])
        else:
            rsi_daily = float(calculate_rsi(df_target["Close"], 14).iloc[-1])

        if df_weekly is not None and len(df_weekly) >= 15:
            rsi_weekly = float(calculate_rsi(df_weekly["Close"], 14).iloc[-1])
        else:
            rsi_weekly = rsi_daily

        adx_val, adx_status = calculate_adx(df_target, 14)
        mfi_val = calculate_mfi(df_target, 14)
        money_flow = "PARA GİRİŞİ ✅" if mfi_val > 50 else "PARA ÇIKIŞI ❌"

        return {
            "price": current_price,
            "rsi_d": rsi_daily,
            "rsi_w": rsi_weekly,
            "adx": adx_val,
            "adx_status": adx_status,
            "mfi": mfi_val,
            "money_flow": money_flow,
        }
    except Exception:
        return None

# ======================================================================
# 📌 PINE SCRIPT BİREBİR İNDİKATÖR MOTORLARI
# ======================================================================
def calculate_leda_indicators(df: pd.DataFrame):
    try:
        if df is None or len(df) < 30:
            return None
        df = df.copy()
        high, low, close, volume = df["High"], df["Low"], df["Close"], df["Volume"]
        hl2 = (high + low) / 2.0
        hlc3 = (high + low + close) / 3.0
        tr = pd.concat([high - low, (high - close.shift(1)).abs(), (low - close.shift(1)).abs()], axis=1).max(axis=1)

        atr_ap = tr.rolling(window=14).mean()
        mf = hlc3 * volume
        upper_mf = mf.where(hlc3 > hlc3.shift(1), 0.0)
        lower_mf = mf.where(hlc3 < hlc3.shift(1), 0.0)
        pos_mf = upper_mf.rolling(window=14).sum()
        neg_mf = lower_mf.rolling(window=14).sum()
        df["mfi"] = 100.0 - (100.0 / (1.0 + (pos_mf / (neg_mf + 1e-10))))

        at = np.zeros(len(df))
        upT = (low - atr_ap * 1.0).values
        dnT = (high + atr_ap * 1.0).values
        mfi_vals = df["mfi"].values

        for i in range(1, len(df)):
            if pd.isna(upT[i]) or pd.isna(dnT[i]):
                at[i] = at[i - 1]
            elif mfi_vals[i] >= 50:
                at[i] = max(upT[i], at[i - 1]) if not np.isnan(at[i - 1]) else upT[i]
            else:
                at[i] = min(dnT[i], at[i - 1]) if not np.isnan(at[i - 1]) else dnT[i]
        df["AlphaTrend"] = at

        atr_st = pine_rma(tr, 7)
        up_st = (hl2 - 3.0 * atr_st).bfill().ffill().values
        dn_st = (hl2 + 3.0 * atr_st).bfill().ffill().values
        trUp = np.zeros(len(df))
        trDn = np.zeros(len(df))
        tsl = np.zeros(len(df))
        trend = np.ones(len(df))
        close_vals = close.values

        for i in range(1, len(df)):
            trUp[i] = max(up_st[i], trUp[i - 1]) if close_vals[i - 1] > trUp[i - 1] else up_st[i]
            trDn[i] = min(dn_st[i], trDn[i - 1]) if close_vals[i - 1] < trDn[i - 1] else dn_st[i]
            if close_vals[i] > trDn[i - 1]:
                trend[i] = 1
            elif close_vals[i] < trUp[i - 1]:
                trend[i] = -1
            else:
                trend[i] = trend[i - 1]
            tsl[i] = trUp[i] if trend[i] == 1 else trDn[i]

        df["TSL"] = tsl

        at_cross_up_tsl = (
            (df["AlphaTrend"] > df["TSL"])
            & (df["AlphaTrend"].shift(1) <= df["TSL"].shift(1))
            & (close > df["AlphaTrend"])
        )

        price_breaks_both_up = (
            (close > df["AlphaTrend"])
            & (close > df["TSL"])
            & (close.shift(1) <= df["AlphaTrend"].shift(1))
            & (close.shift(1) <= df["TSL"].shift(1))
        )

        df["buy"] = at_cross_up_tsl | price_breaks_both_up
        return df
    except Exception:
        return None

def check_hu_cross_signal(df: pd.DataFrame) -> bool:
    len1, len2, smoothLen = 200, 400, 20
    if df is None or len(df) < len2 + smoothLen + 2:
        return False
    close = df["Close"].copy()
    hu_base1 = wma(close, len1).bfill().ffill()
    hu_base2 = wma(close, len2).bfill().ffill()
    hu_raw = ((2.0 * hu_base1) - hu_base2).bfill().ffill()
    hu_line = wma(hu_raw, smoothLen).bfill().ffill()
    cross_up = (close > hu_line) & (close.shift(1) <= hu_line.shift(1))
    return bool(cross_up.iloc[-1])

def check_mavilim_signal(df: pd.DataFrame) -> bool:
    if df is None or len(df) < 55:
        return False
    close = df["Close"].copy()
    k1 = close
    k2 = wma(k1, 3)
    k3 = wma(k2, 5)
    k4 = wma(k3, 8)
    k5 = wma(k4, 13)
    k6 = wma(k5, 21)
    k7 = wma(k6, 34).bfill().ffill()
    cross_up = (close > k7) & (close.shift(1) <= k7.shift(1))
    trend_up = k7.iloc[-1] > k7.iloc[-2]
    return bool(cross_up.iloc[-1] and trend_up)

def check_triple_confluence_signal(df: pd.DataFrame) -> bool:
    if df is None or len(df) < 85:
        return False
    df_leda = calculate_leda_indicators(df)
    if df_leda is None or "buy" not in df_leda.columns:
        return False
    close = df["Close"].copy()
    k1 = close
    k2 = wma(k1, 3)
    k3 = wma(k2, 5)
    k4 = wma(k3, 8)
    k5 = wma(k4, 13)
    k6 = wma(k5, 21)
    mavilim = wma(k6, 34).bfill().ffill()
    wma79 = wma(close, 79).bfill().ffill()

    leda_buy = bool(df_leda["buy"].iloc[-1])
    mavilim_cross = bool((close.iloc[-1] > mavilim.iloc[-1]) and (close.iloc[-2] <= mavilim.iloc[-2]))
    wma79_cross = bool((close.iloc[-1] > wma79.iloc[-1]) and (close.iloc[-2] <= wma79.iloc[-2]))
    return bool(leda_buy and mavilim_cross and wma79_cross)

def calculate_rsi_most_matrix(
    series_close: pd.Series,
    rsi_len: int = 14,
    most_sma: int = 3,
    most_ema: int = 2,
    mov_mid: int = 40,
    mov_long: int = 160,
):
    rsi_val = calculate_rsi(series_close, rsi_len)
    sma_rsi = rsi_val.rolling(window=most_sma).mean().bfill().ffill()
    base = sma_rsi.ewm(span=most_ema, adjust=False).mean()
    mov40 = base.ewm(span=mov_mid, adjust=False).mean()
    mov160 = base.ewm(span=mov_long, adjust=False).mean()

    bm_cross = bool(
        (mov40.iloc[-1] > mov160.iloc[-1] and mov40.iloc[-2] <= mov160.iloc[-2])
        or (len(mov40) >= 3 and mov40.iloc[-2] > mov160.iloc[-2] and mov40.iloc[-3] <= mov160.iloc[-3])
    )
    near_50 = bool(mov40.iloc[-1] >= 48 or mov40.iloc[-2] >= 48)
    blue_cross_red_above_50 = bool(bm_cross and near_50)

    return {
        "base": base,
        "mov40": mov40,
        "mov160": mov160,
        "blue_cross_red_above_50": blue_cross_red_above_50,
    }

def check_daily_mov40_cross_30_up(df_daily: pd.DataFrame):
    """
    Günlük (1G) mumlarda mavi çizginin (mov40) alt bant 30 seviyesini yukarı kesmesini kontrol eder.
    """
    try:
        if df_daily is None or len(df_daily) < 45:
            return False, None, None
        close = df_daily["Close"].astype(float)
        rsi_series = calculate_rsi(close, 14)
        mov40 = calculate_mov40(close)

        if len(mov40) < 2:
            return False, None, None

        prev_val = float(mov40.iloc[-2])
        curr_val = float(mov40.iloc[-1])

        crossed_up = (curr_val > 30.0) and (prev_val <= 30.0)
        if not crossed_up:
            return False, None, None

        adx_val, adx_status = calculate_adx(df_daily, 14)
        mfi_val = calculate_mfi(df_daily, 14)
        metrics = {
            "price": float(close.iloc[-1]),
            "rsi_d": float(rsi_series.iloc[-1]),
            "mov40_prev": prev_val,
            "mov40_curr": curr_val,
            "adx": adx_val,
            "adx_status": adx_status,
            "mfi": mfi_val,
            "money_flow": "PARA GİRİŞİ ✅" if mfi_val > 50 else "PARA ÇIKIŞI ❌",
        }
        return True, metrics, None
    except Exception:
        return False, None, None

def check_daily_sari30_macd_below_zero_al(df_daily: pd.DataFrame) -> bool:
    try:
        if df_daily is None or len(df_daily) < 35:
            return False
        close = df_daily["Close"].astype(float)

        rsi_val = calculate_rsi(close, 14)
        sma_rsi = rsi_val.rolling(window=3).mean().bfill().ffill()
        base = sma_rsi.ewm(span=2, adjust=False).mean()

        n_base = len(base)
        sari_30_yukari_2mum = False
        for i in range(max(1, n_base - 2), n_base):
            if float(base.iloc[i]) > 30.0 and float(base.iloc[i - 1]) <= 30.0:
                sari_30_yukari_2mum = True
                break

        if not sari_30_yukari_2mum:
            return False

        exp12 = close.ewm(span=12, adjust=False).mean()
        exp26 = close.ewm(span=26, adjust=False).mean()
        macd_line = exp12 - exp26
        signal_line = macd_line.ewm(span=9, adjust=False).mean()

        n_macd = len(macd_line)
        macd_alt_0_yukari_kesisim = False
        for i in range(max(1, n_macd - 2), n_macd):
            crossed_up = (
                float(macd_line.iloc[i]) > float(signal_line.iloc[i])
                and float(macd_line.iloc[i - 1]) <= float(signal_line.iloc[i - 1])
            )
            below_zero = float(macd_line.iloc[i]) < 0.0 and float(signal_line.iloc[i]) < 0.0
            if crossed_up and below_zero:
                macd_alt_0_yukari_kesisim = True
                break

        return bool(sari_30_yukari_2mum and macd_alt_0_yukari_kesisim)
    except Exception:
        return False

def fetch_bomba_daily_tickers() -> set:
    try:
        url = "https://scanner.tradingview.com/turkey/scan"
        payload = {
            "markets": ["turkey"],
            "symbols": {"query": {"types": []}},
            "columns": [
                "name", "close", "change", "volume",
                "Recommend.All", "MACD.macd", "MACD.signal",
                "Ichimoku.CLine", "Ichimoku.BLine"
            ],
            "filter": [
                {"left": "change", "operation": "in_range", "right": [1, 10]},
                {"left": "volume", "operation": "greater", "right": 1000000},
                {"left": "MACD.macd", "operation": "crosses", "right": "MACD.signal"},
                {"left": "Ichimoku.CLine", "operation": "egreater", "right": "Ichimoku.BLine"},
                {"left": "Recommend.All", "operation": "greater", "right": 0.1}
            ],
            "sort": {"sortBy": "name", "sortOrder": "asc"},
            "range": [0, 500]
        }
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/json"
        }
        resp = req.post(url, json=payload, headers=headers, timeout=15)
        if resp.status_code != 200:
            return set()

        rows = resp.json().get("data", [])
        tickers = set()
        for row in rows:
            vals = row.get("d", [])
            if vals and vals[0]:
                tickers.add(str(vals[0]).strip().upper())
        return tickers
    except Exception as e:
        print(f"Bomba Günlük TradingView Tarama Hatası: {e}", file=sys.stderr)
        return set()

# ======================================================================
# 🧭 TRADINGVIEW TEKNİK ÖZET ÇEKİCİ (GÜNLÜK & HAFTALIK)
# ======================================================================
def _score_to_summary(rec_val):
    if rec_val is None:
        return None
    score = max(-1.0, min(1.0, float(rec_val)))

    if score >= 0.5:
        summary = "GÜÇLÜ AL 🚀"
    elif score > 0.1:
        summary = "AL ✅"
    elif score > -0.1:
        summary = "NÖTR ⚖️"
    elif score > -0.5:
        summary = "SAT ❌"
    else:
        summary = "GÜÇLÜ SAT 🔻"

    buy_count = int(round(((score + 1.0) / 2.0) * 26))
    sell_count = int(round(((1.0 - score) / 2.0) * 26))
    neutral_count = max(0, 26 - buy_count - sell_count)

    diff = 26 - (buy_count + neutral_count + sell_count)
    neutral_count = max(0, neutral_count + diff)

    return {
        "buy": buy_count,
        "neutral": neutral_count,
        "sell": sell_count,
        "summary": summary
    }

def get_tv_technicals_both(ticker: str):
    url = "https://scanner.tradingview.com/turkey/scan"
    payload = {
        "symbols": {
            "tickers": [f"BIST:{ticker}"],
            "query": {"types": []}
        },
        "columns": [
            "Recommend.All",
            "Recommend.All|1W"
        ]
    }
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/json"
    }

    try:
        resp = req.post(url, json=payload, headers=headers, timeout=8)
        if resp.status_code != 200:
            return None, None

        data = resp.json().get("data", [])
        if not data or not data[0].get("d"):
            return None, None

        row = data[0]["d"]
        d_res = _score_to_summary(row[0] if len(row) > 0 else None)
        w_res = _score_to_summary(row[1] if len(row) > 1 else None)
        return d_res, w_res
    except Exception:
        return None, None

# ======================================================================
# 🚀 PRO BÜLTEN KART FORMATLAYICI + 14 GÜNLÜK HAFIZA HATIRLATMASI
# ======================================================================
def send_reminder_if_matched(ticker: str, strategy_title: str, price: float, tv_link: str):
    eslesmeler = farkli_strateji_hatirlatmasi_bul(ticker, strategy_title, HATIRLATMA_GUN_ESIGI, GECMIS_DOSYASI)
    if not eslesmeler:
        return

    satirlar = [
        f"🔔 <b>14 GÜNLÜK HAFIZA HATIRLATMASI</b> 🔔",
        f"🎯 <b>Hisse:</b> <a href='{tv_link}'><b>{ticker}</b></a> ({price:.2f} ₺)",
        f"🆕 <b>Bugünkü Strateji:</b> {strategy_title}",
        f"📚 <b>Son {HATIRLATMA_GUN_ESIGI} Gün İçinde Farklı Stratejide Çıktı:</b>",
    ]
    for e in eslesmeler[-5:]:
        zaman_notu = "bugün" if e["gun_once"] == 0 else f"{e['gun_once']} gün önce"
        satirlar.append(f"• <b>{e['strateji']}</b> — {zaman_notu} ({e['tarih']}, {e['fiyat']:.2f} ₺)")

    telegram_gonder("\n".join(satirlar))

def send_pro_report(strategy_title: str, ticker: str, tv_link: str, pro: dict, badge: str = "", tv_tf: str = "D"):
    send_reminder_if_matched(ticker, strategy_title, pro["price"], tv_link)

    badge_line = f"<b>{badge}</b>\n" if badge else ""
    tv_d, tv_w = get_tv_technicals_both(ticker)

    tv_lines = ""
    if tv_d:
        tv_lines += (
            f"🧭 <b>G:</b> {tv_d['buy']} Al | {tv_d['neutral']} Nötr | {tv_d['sell']} Sat "
            f"(<b>{tv_d['summary']}</b>)\n"
        )
    if tv_w:
        tv_lines += (
            f"🧭 <b>H:</b> {tv_w['buy']} Al | {tv_w['neutral']} Nötr | {tv_w['sell']} Sat "
            f"(<b>{tv_w['summary']}</b>)\n"
        )

    msg = (
        f"💎 <b>EMEKLİ PRO BÜLTEN</b> 💎\n"
        f"📌 <b>Strateji:</b> {strategy_title}\n"
        f"{badge_line}"
        f"🎯 <b>Hisse:</b> <a href='{tv_link}'><b>{ticker}</b></a>\n"
        f"💲 <b>Fiyat:</b> {pro['price']:.2f} ₺\n"
        f"{tv_lines}"
        f"📊 <b>Osilatörler</b>\n"
        f"💹 Günlük RSI: <b>{pro['rsi_d']:.2f}</b>\n"
        f"💹 Haftalık RSI: <b>{pro['rsi_w']:.2f}</b>\n"
        f"💪 ADX: <b>{pro['adx']:.2f} ({pro['adx_status']})</b>\n"
        f"💥 <b>{pro['money_flow']}</b> (MFI: {pro['mfi']:.1f})\n"
        f"<i>ℹ️ Otomatik Akıllı Sinyal Sistemi</i>"
    )
    telegram_gonder(msg)
    gecmise_kaydet(ticker, strategy_title, pro["price"], GECMIS_DOSYASI)

# ======================================================================
# 🚀 ANA TARAMA MOTORU
# ======================================================================
def run_targeted_screener():
    gecmis_dosyasini_hazirla(GECMIS_DOSYASI)
    conn = get_db_connection()
    print(f"🚀 Seçilen Strateji Çalıştırılıyor: {SELECTED_STRATEGY} | Hisse Sayısı: {len(BIST_STOCK_LIST)}")
    telegram_gonder(
        f"🎯 <b>Emekli Sinyal Tarama Başlatıldı.</b>\n"
        f"📊 Mod: <b>{SELECTED_STRATEGY}</b>\n"
        f"🤖 Bot aktif ve tarama gerçekleştiriliyor...\n"
        f"🔍 Kendi kullandığınız indikatörler ile kontrol ediniz.\n"
        f"📰 Güncel piyasa verilerini ve haberleri takip etmeyi unutmayın.\n"
        f"📈 Taranan Hisse: <b>{len(BIST_STOCK_LIST)}</b>\n"
        f"⚠️ <i>Sinyaller bilgi amaçlıdır, Yatırım Tavsiyesi Değildir.</i>"
    )

    s1_uzun_ralli = []
    s4_uclu_kesisim = []

    s5_leda_d_sade = []
    s7_leda_w_sade = []

    s9_hu_d_sade = []
    s11_mav_w_sade = []
    s7_bomba_d_sade = []
    s_gunluk_sari30_macd0 = []
    s9_mov40_30_up = []

    bomba_tickers = fetch_bomba_daily_tickers()

    try:
        for i in range(0, len(BIST_STOCK_LIST), BATCH_SIZE):
            batch = BIST_STOCK_LIST[i : i + BATCH_SIZE]
            try:
                data_1d = yf.download(
                    batch,
                    interval="1d",
                    period="max",
                    progress=False,
                    group_by="ticker",
                    auto_adjust=True,
                    threads=False,
                )
                data_1wk = yf.download(
                    batch,
                    interval="1wk",
                    period="max",
                    progress=False,
                    group_by="ticker",
                    auto_adjust=True,
                    threads=False,
                )

                for full_ticker in batch:
                    ticker = full_ticker.replace(".IS", "")

                    try:
                        df_d = data_1d[full_ticker].dropna(how="all") if len(batch) > 1 else data_1d.dropna(how="all")
                        if not df_d.empty:
                            df_d = df_d.dropna(subset=["Close", "High", "Low", "Volume"])
                    except Exception:
                        df_d = pd.DataFrame()

                    try:
                        df_w = data_1wk[full_ticker].dropna(how="all") if len(batch) > 1 else data_1wk.dropna(how="all")
                        if not df_w.empty:
                            df_w = df_w.dropna(subset=["Close", "High", "Low", "Volume"])
                    except Exception:
                        df_w = pd.DataFrame()

                    leda_d_signal = False
                    leda_w_signal = False

                    # 1. Uzun Vade Ralli
                    if not df_d.empty and len(df_d) >= 180:
                        res_r = calculate_rsi_most_matrix(df_d["Close"])
                        if res_r["blue_cross_red_above_50"]:
                            st_name = "💎 1. UZUN VADE RALLİ"
                            if not signal_already_sent(conn, ticker, st_name):
                                tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=D"
                                pro_d = calculate_pro_metrics(df_d, df_w, df_d)
                                if pro_d:
                                    s1_uzun_ralli.append((ticker, tv_link, pro_d, "", "D"))
                                    mark_signal_sent(conn, ticker, st_name)

                    # 4. Üçlü Kesişim
                    if not df_d.empty and check_triple_confluence_signal(df_d):
                        st_name = "💥 4. ÜÇLÜ KESİŞİM (GÜNLÜK)"
                        if not signal_already_sent(conn, ticker, st_name):
                            tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=D"
                            pro_d = calculate_pro_metrics(df_d, df_w, df_d)
                            if pro_d:
                                s4_uclu_kesisim.append((ticker, tv_link, pro_d, "", "D"))
                                mark_signal_sent(conn, ticker, st_name)
                    elif not df_w.empty and check_triple_confluence_signal(df_w):
                        st_name = "💥 4. ÜÇLÜ KESİŞİM (HAFTALIK)"
                        if not signal_already_sent(conn, ticker, st_name):
                            tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=W"
                            pro_w = calculate_pro_metrics(df_w, df_w, df_d)
                            if pro_w:
                                s4_uclu_kesisim.append((ticker, tv_link, pro_w, "", "W"))
                                mark_signal_sent(conn, ticker, st_name)

                    # LEDA KONTROLLERİ (Günlük ve Haftalık Sade)
                    if not df_d.empty and len(df_d) >= 35:
                        res_leda_d = calculate_leda_indicators(df_d)
                        if res_leda_d is not None and bool(res_leda_d["buy"].iloc[-1]):
                            leda_d_signal = True
                            st_sade = "📊 LEDA GÜNLÜK (SADE)"
                            if not signal_already_sent(conn, ticker, st_sade):
                                tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=D"
                                pro_d = calculate_pro_metrics(df_d, df_w, df_d)
                                if pro_d:
                                    s5_leda_d_sade.append((ticker, tv_link, pro_d, "", "D"))
                                    mark_signal_sent(conn, ticker, st_sade)

                    if not df_w.empty and len(df_w) >= 35:
                        res_leda_w = calculate_leda_indicators(df_w)
                        if res_leda_w is not None and bool(res_leda_w["buy"].iloc[-1]):
                            leda_w_signal = True
                            st_sade_w = "📊 LEDA HAFTALIK (SADE)"
                            if not signal_already_sent(conn, ticker, st_sade_w):
                                tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=W"
                                pro_w = calculate_pro_metrics(df_w, df_w, df_d)
                                if pro_w:
                                    s7_leda_w_sade.append((ticker, tv_link, pro_w, "", "W"))
                                    mark_signal_sent(conn, ticker, st_sade_w)

                    # ⭐ ÇİFTE ONAY KONTROLÜ (Hem Günlük Hem Haftalık Leda Al Sinyali)
                    if leda_d_signal and leda_w_signal:
                        st_double = "⭐ ÇİFTE ZAMAN DİLİMİ ONAYI (GÜNLÜK + HAFTALIK LEDA)"
                        if not signal_already_sent(conn, ticker, st_double):
                            tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=W"
                            pro_w = calculate_pro_metrics(df_w, df_w, df_d)
                            if pro_w:
                                send_pro_report(st_double, ticker, tv_link, pro_w, "⭐ GÜNLÜK & HAFTALIK ÇİFTE ONAY", "W")
                                mark_signal_sent(conn, ticker, st_double)

                    # HU KONTROLÜ (Sade - Günlük)
                    if not df_d.empty and check_hu_cross_signal(df_d):
                        st_hu_sade = "💎 HU GÜNLÜK (SADE)"
                        if not signal_already_sent(conn, ticker, st_hu_sade):
                            tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=D"
                            pro_d = calculate_pro_metrics(df_d, df_w, df_d)
                            if pro_d:
                                s9_hu_d_sade.append((ticker, tv_link, pro_d, "", "D"))
                                mark_signal_sent(conn, ticker, st_hu_sade)

                    # MAVİLİM KONTROLÜ (Sade - Haftalık)
                    if not df_w.empty and check_mavilim_signal(df_w):
                        st_mav_sade = "🌊 MAVİLİM HAFTALIK (SADE)"
                        if not signal_already_sent(conn, ticker, st_mav_sade):
                            tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=W"
                            pro_w = calculate_pro_metrics(df_w, df_w, df_d)
                            if pro_w:
                                s11_mav_w_sade.append((ticker, tv_link, pro_w, "", "W"))
                                mark_signal_sent(conn, ticker, st_mav_sade)

                    # 7. BOMBA GÜNLÜK
                    if not df_d.empty and ticker.upper() in bomba_tickers:
                        st_bomba = "💣 7. BOMBA GÜNLÜK"
                        if not signal_already_sent(conn, ticker, st_bomba):
                            tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=D"
                            pro_d = calculate_pro_metrics(df_d, df_w, df_d)
                            if pro_d:
                                s7_bomba_d_sade.append((ticker, tv_link, pro_d, "", "D"))
                                mark_signal_sent(conn, ticker, st_bomba)

                    # 📈 GÜNLÜK (1G) SARI 30 KESİŞİM + MACD (<0) SİNYAL YUKARI KESİŞİM AL
                    if not df_d.empty and check_daily_sari30_macd_below_zero_al(df_d):
                        st_sari30_macd = "📈 1G SARI (30) KESİŞİM + MACD (<0) AL"
                        if not signal_already_sent(conn, ticker, st_sari30_macd):
                            tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=D"
                            pro_d = calculate_pro_metrics(df_d, df_w, df_d)
                            if pro_d:
                                s_gunluk_sari30_macd0.append((ticker, tv_link, pro_d, "📈 Sinyal: AL (1G Sarı>30 & MACD<0)", "D"))
                                mark_signal_sent(conn, ticker, st_sari30_macd)

                    # 🔵 9. GÜNLÜK MOV40 > 30 YUKARI KESİŞİM
                    matched_mov40, mov40_info, _ = check_daily_mov40_cross_30_up(df_d)
                    if matched_mov40 and mov40_info:
                        st_mov40_30 = "🔵 9. MOV40 > 30 YUKARI KESİŞİM (1G)"
                        if not signal_already_sent(conn, ticker, st_mov40_30):
                            tv_link = f"https://www.tradingview.com/chart/?symbol=BIST%3A{ticker}&interval=D"
                            pro_d = calculate_pro_metrics(df_d, df_w, df_d)
                            if pro_d:
                                badge_mov40 = f"🔵 MOV40: {mov40_info['mov40_prev']:.2f} → {mov40_info['mov40_curr']:.2f} (>30)"
                                s9_mov40_30_up.append((ticker, tv_link, pro_d, badge_mov40, "D"))
                                mark_signal_sent(conn, ticker, st_mov40_30)

            except Exception as e:
                print(f"Batch Hatası: {e}", file=sys.stderr)
                traceback.print_exc()

            time.sleep(DELAY_BETWEEN_BATCHES)

        def report_strategy(title: str, items: list):
            if items:
                for ticker, tv_link, pro, badge, tv_tf in items:
                    send_pro_report(title, ticker, tv_link, pro, badge, tv_tf)

        report_strategy("1️⃣ RALLİ BAŞLANGIÇ", s1_uzun_ralli)
        report_strategy("2️⃣ ÜÇLÜ KESİŞİM", s4_uclu_kesisim)
        report_strategy("3️⃣ LEDA GÜNLÜK", s5_leda_d_sade)
        report_strategy("4️⃣ LEDA HAFTALIK", s7_leda_w_sade)
        report_strategy("5️⃣ HU GÜNLÜK", s9_hu_d_sade)
        report_strategy("6️⃣ MAVİLİM HAFTALIK", s11_mav_w_sade)
        report_strategy("7️⃣ BOMBA GÜNLÜK", s7_bomba_d_sade)
        report_strategy("8️⃣ ÖZEL AL", s_gunluk_sari30_macd0)
        report_strategy("9️⃣ MOV40 > 30 (1G)", s9_mov40_30_up)

        telegram_gonder("🏁 <b>Pro Tarama Tamamlandı.</b>")
    finally:
        conn.close()

if __name__ == "__main__":
    run_targeted_screener()
