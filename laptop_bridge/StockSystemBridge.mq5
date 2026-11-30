//+------------------------------------------------------------------+
//|                                            StockSystemBridge.mq5 |
//|  StockSystem MT5 LIVE bridge — runs INSIDE MetaTrader 5 as an    |
//|  Expert Advisor. No .bat file, no terminal window, no separate   |
//|  bridge program. Attach it once to any chart and it publishes    |
//|  the account snapshot + heartbeat itself while MT5 is open.      |
//|                                                                  |
//|  Every InpIntervalSeconds (default 30) it reads:                 |
//|    - account info (login, broker, server, balance, equity)       |
//|    - open positions (symbol, BUY/SELL, volume, entry, current,   |
//|      SL, TP, profit, open time) — SL/TP exactly as MT5 holds     |
//|      them, never invented                                        |
//|    - closed deals (paired IN/OUT by position id, with TP/SL/     |
//|      manual exit reason)                                         |
//|    - symbols selected in Market Watch                            |
//|  and writes the SAME two JSON files the dashboard already reads: |
//|    data/mt5_live.json                (snapshot: open + closed)   |
//|    data/mt5_bridge_heartbeat.json    (terminal_open + account)   |
//|                                                                  |
//|  How the files reach the dashboard (Streamlit Cloud cannot see   |
//|  the laptop's disk):                                             |
//|    1. GitHub route (default, InpUploadToGithub=true): the EA      |
//|       PUTs both files to the repo via the GitHub Contents API    |
//|       (needs InpGithubToken — a classic token with repo scope).  |
//|       The dashboard restores them from the repo on boot.         |
//|    2. Local route (no token): the files are written to           |
//|       MQL5/Files/StockSystem/ on the laptop only. The dashboard  |
//|       cannot see them until they are copied to the repo — set    |
//|       a token for the live result.                               |
//|                                                                  |
//|  Setup (once):                                                    |
//|    1. Copy this file to                                           |
//|       C:\Program Files\Doo Prime MT5\MQL5\Experts\               |
//|    2. Open MetaEditor, compile it (F7) — no errors.              |
//|    3. In MT5: Tools > Options > Expert Advisors > tick           |
//|       "Allow WebRequest for listed URL" and add                  |
//|       https://api.github.com                                     |
//|    4. Drag StockSystemBridge onto any chart (e.g. EURUSD),       |
//|       tick "Allow Algo Trading", set InpGithubToken, click OK.   |
//|    5. Leave MT5 open. The dashboard shows MT5 OPEN within a     |
//|       minute. No .bat, no black window. Remove the EA from the   |
//|       chart to stop it.                                          |
//+------------------------------------------------------------------+
#property copyright "StockSystem"
#property version   "1.00"
#property strict

//--- Inputs
input int    InpIntervalSeconds = 30;                    // Publish every N seconds
input string InpGithubToken     = "";                    // GitHub token (repo scope); empty = local files only
input string InpGithubRepo      = "dalakrue/StockSystem"; // owner/repo
input bool   InpUploadToGithub  = true;                  // Upload snapshot + heartbeat to GitHub
input int    InpMaxClosedDeals  = 200;                   // Closed deals kept in the snapshot

//--- File names (written under MQL5/Files/ for the local route)
#define LOCAL_DIR      "StockSystem\\"
#define SNAPSHOT_FILE  (LOCAL_DIR + "mt5_live.json")
#define HEARTBEAT_FILE (LOCAL_DIR + "mt5_bridge_heartbeat.json")

//+------------------------------------------------------------------+
//| Small helpers                                                    |
//+------------------------------------------------------------------+
string JsonEscape(const string s)
{
   string out = "";
   for(int i = 0; i < StringLen(s); i++)
   {
      ushort c = StringGetCharacter(s, i);
      if(c == '\\')      out += "\\\\";
      else if(c == '"')  out += "\\\"";
      else if(c == '\n') out += "\\n";
      else if(c == '\r') out += "\\r";
      else if(c == '\t') out += "\\t";
      else               out += ShortToString(c);
   }
   return out;
}

// "2026-11-30T20:43:52+00:00" from a GMT datetime.
string IsoUtc(const datetime t)
{
   MqlDateTime st;
   TimeToStruct(t, st);
   return StringFormat("%04d-%02d-%02dT%02d:%02d:%02d+00:00",
                       st.year, st.mon, st.day, st.hour, st.min, st.sec);
}

// One pip in price units: 0.0001 for 4/5-digit pairs, 0.01 for JPY.
double PipSize(const string sym)
{
   double point = SymbolInfoDouble(sym, SYMBOL_POINT);
   if(point <= 0) point = 0.0001;
   int digits = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
   if(digits == 3 || digits == 5)
      return point * 10.0;
   return point;
}

int PriceDigits(const string sym)
{
   int d = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
   return (d > 0 ? d : 5);
}

string FmtPrice(const string sym, const double v)
{
   if(v == 0.0) return "0";
   return DoubleToString(v, PriceDigits(sym));
}

// Base64-encode a UTF-8 string (GitHub Contents API needs it).
string Base64Encode(const string s)
{
   uchar src[];
   int n = StringToCharArray(s, src, 0, WHOLE_ARRAY, CP_UTF8);
   if(n <= 0) return "";
   ArrayResize(src, n - 1);               // drop the trailing '\0'
   uchar key[];
   uchar dst[];
   if(!CryptEncode(CRYPT_BASE64, src, key, dst))
      return "";
   return CharArrayToString(dst, 0, ArraySize(dst), CP_UTF8);
}

//+------------------------------------------------------------------+
//| GitHub Contents API (WebRequest — allow https://api.github.com   |
//| in Tools > Options > Expert Advisors)                            |
//+------------------------------------------------------------------+
string GithubGetSha(const string repo_path)
{
   string url = "https://api.github.com/repos/" + InpGithubRepo
              + "/contents/" + repo_path;
   string headers = "Authorization: Bearer " + InpGithubToken + "\r\n"
                  + "Accept: application/vnd.github+json\r\n"
                  + "User-Agent: StockSystem-MT5-EA\r\n";
   char data[];
   char result[];
   string result_headers[];
   ResetLastError();
   int code = WebRequest("GET", url, headers, 20000, data, result, result_headers);
   if(code != 200)
      return "";                          // file does not exist yet — fine
   string body = CharArrayToString(result, 0, ArraySize(result), CP_UTF8);
   int p = StringFind(body, "\"sha\":\"");
   if(p < 0) return "";
   int a = p + 7;
   int b = StringFind(body, "\"", a);
   if(b < 0) return "";
   return StringSubstr(body, a, b - a);
}

// PUT one file to the repo. Returns the HTTP code, or -1 on error.
int GithubPutFile(const string repo_path, const string json)
{
   string sha = GithubGetSha(repo_path);
   string content = Base64Encode(json);
   if(content == "")
   {
      Print("StockSystemBridge: base64 encode failed for ", repo_path);
      return -1;
   }
   string body = "{\"message\":\"MT5 live snapshot (EA)\",\"content\":\""
               + content + "\"";
   if(sha != "")
      body += ",\"sha\":\"" + sha + "\"";
   body += "}";
   string url = "https://api.github.com/repos/" + InpGithubRepo
              + "/contents/" + repo_path;
   string headers = "Authorization: Bearer " + InpGithubToken + "\r\n"
                  + "Accept: application/vnd.github+json\r\n"
                  + "User-Agent: StockSystem-MT5-EA\r\n"
                  + "Content-Type: application/json\r\n";
   uchar data[];
   StringToCharArray(body, data, 0, WHOLE_ARRAY, CP_UTF8);
   ArrayResize(data, StringLen(body));
   char result[];
   string result_headers[];
   ResetLastError();
   int code = WebRequest("PUT", url, headers, 20000, data, result, result_headers);
   if(code < 0)
      Print("StockSystemBridge: WebRequest PUT failed, error ", GetLastError());
   return code;
}

// Write one JSON string to MQL5/Files (local route).
bool WriteLocalFile(const string file, const string json)
{
   int h = FileOpen(file, FILE_WRITE | FILE_TXT | FILE_ANSI);
   if(h == INVALID_HANDLE)
   {
      Print("StockSystemBridge: cannot open ", file, " error ", GetLastError());
      return false;
   }
   FileWriteString(h, json);
   FileClose(h);
   return true;
}

//+------------------------------------------------------------------+
//| Build the two JSON payloads — same shape as laptop_bridge/       |
//| mt5_bridge.py, so the dashboard reads them unchanged.            |
//+------------------------------------------------------------------+
string BuildHeartbeat(const string symbols_open_json)
{
   return StringFormat(
      "{\"terminal_open\":true,\"process\":\"terminal64.exe\","
      "\"broker\":\"%s\",\"server\":\"%s\",\"account\":%s,\"login\":%s,"
      "\"terminal_path\":null,\"symbols_open\":[%s],"
      "\"updated_at_utc\":\"%s\",\"source\":\"ea\"}",
      JsonEscape(AccountInfoString(ACCOUNT_COMPANY)),
      JsonEscape(AccountInfoString(ACCOUNT_SERVER)),
      IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN)),
      IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN)),
      symbols_open_json,
      IsoUtc(TimeGMT()));
}

string BuildSnapshot(const string open_json, const string closed_json)
{
   return StringFormat(
      "{\"account\":%s,\"broker\":\"%s\",\"server\":\"%s\","
      "\"balance\":%.2f,\"equity\":%.2f,"
      "\"open\":[%s],\"closed\":[%s],"
      "\"updated_at_utc\":\"%s\",\"source\":\"ea\"}",
      IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN)),
      JsonEscape(AccountInfoString(ACCOUNT_COMPANY)),
      JsonEscape(AccountInfoString(ACCOUNT_SERVER)),
      AccountInfoDouble(ACCOUNT_BALANCE),
      AccountInfoDouble(ACCOUNT_EQUITY),
      open_json, closed_json,
      IsoUtc(TimeGMT()));
}

//+------------------------------------------------------------------+
//| Publish once: read MT5, build JSON, write local + GitHub.        |
//+------------------------------------------------------------------+
void Publish()
{
   //--- Symbols selected in Market Watch
   string syms = "";
   int total_sym = SymbolsTotal(true);
   for(int i = 0; i < total_sym; i++)
   {
      string s = SymbolName(i, true);
      if(s == "") continue;
      if(syms != "") syms += ",";
      syms += "\"" + JsonEscape(s) + "\"";
   }

   //--- Open positions (SL/TP exactly as MT5 holds them)
   string open_json = "";
   int open_count = 0;
   int total_pos = PositionsTotal();
   for(int i = 0; i < total_pos; i++)
   {
      ulong ticket = PositionGetTicket(i);
      if(ticket == 0) continue;
      string sym = PositionGetString(POSITION_SYMBOL);
      long   type = PositionGetInteger(POSITION_TYPE);
      double vol  = PositionGetDouble(POSITION_VOLUME);
      double open = PositionGetDouble(POSITION_PRICE_OPEN);
      double cur  = PositionGetDouble(POSITION_PRICE_CURRENT);
      double tp   = PositionGetDouble(POSITION_TP);
      double sl   = PositionGetDouble(POSITION_SL);
      datetime t  = (datetime)PositionGetInteger(POSITION_TIME);
      double pip  = PipSize(sym);
      double dir  = (type == POSITION_TYPE_BUY) ? 1.0 : -1.0;
      double gross = (pip > 0) ? dir * (cur - open) / pip : 0.0;
      if(open_json != "") open_json += ",";
      open_json += StringFormat(
         "{\"ticket\":%s,\"symbol\":\"%s\",\"direction\":\"%s\","
         "\"volume\":%.2f,\"entry\":%s,\"current\":%s,"
         "\"tp\":%s,\"sl\":%s,\"opened_at_utc\":\"%s\","
         "\"gross_pips\":%.1f}",
         IntegerToString(ticket), JsonEscape(sym),
         (type == POSITION_TYPE_BUY ? "BUY" : "SELL"),
         vol, FmtPrice(sym, open), FmtPrice(sym, cur),
         FmtPrice(sym, tp), FmtPrice(sym, sl),
         IsoUtc(t), gross);
      open_count++;
   }

   //--- Closed deals: pair each OUT deal with its IN deal by
   //--- position id, so gross pips come from real entry/exit.
   string closed_json = "";
   int closed_count = 0;
   if(HistorySelect(0, TimeCurrent()))
   {
      int total_deals = HistoryDealsTotal();
      for(int i = total_deals - 1; i >= 0 && closed_count < InpMaxClosedDeals; i--)
      {
         ulong ticket = HistoryDealGetTicket(i);
         if(ticket == 0) continue;
         if(HistoryDealGetInteger(ticket, DEAL_ENTRY) != DEAL_ENTRY_OUT)
            continue;
         string sym = HistoryDealGetString(ticket, DEAL_SYMBOL);
         long   dtype = HistoryDealGetInteger(ticket, DEAL_TYPE);
         long   posid = HistoryDealGetInteger(ticket, DEAL_POSITION_ID);
         double vol  = HistoryDealGetDouble(ticket, DEAL_VOLUME);
         double exit = HistoryDealGetDouble(ticket, DEAL_PRICE);
         datetime ct = (datetime)HistoryDealGetInteger(ticket, DEAL_TIME);
         long   reason = HistoryDealGetInteger(ticket, DEAL_REASON);
         // Find the matching IN deal (same position id).
         double entry = 0.0;
         datetime ot = 0;
         for(int j = 0; j < total_deals; j++)
         {
            ulong t2 = HistoryDealGetTicket(j);
            if(t2 == 0 || t2 == ticket) continue;
            if(HistoryDealGetInteger(t2, DEAL_ENTRY) != DEAL_ENTRY_IN) continue;
            if(HistoryDealGetInteger(t2, DEAL_POSITION_ID) != posid) continue;
            entry = HistoryDealGetDouble(t2, DEAL_PRICE);
            ot = (datetime)HistoryDealGetInteger(t2, DEAL_TIME);
            break;
         }
         string exit_reason = "OTHER";
         if(reason == DEAL_REASON_TP)        exit_reason = "TP";
         else if(reason == DEAL_REASON_SL)   exit_reason = "SL";
         else if(reason == DEAL_REASON_CLIENT ||
                 reason == DEAL_REASON_MOBILE ||
                 reason == DEAL_REASON_WEB)   exit_reason = "MANUAL";
         double pip = PipSize(sym);
         double dir = (dtype == DEAL_TYPE_BUY) ? 1.0 : -1.0;
         double gross = (entry > 0 && pip > 0) ? dir * (exit - entry) / pip : 0.0;
         if(closed_json != "") closed_json += ",";
         closed_json += StringFormat(
            "{\"ticket\":%s,\"symbol\":\"%s\",\"direction\":\"%s\","
            "\"volume\":%.2f,\"entry\":%s,\"exit\":%s,"
            "\"opened_at_utc\":\"%s\",\"closed_at_utc\":\"%s\","
            "\"gross_pips\":%.1f,\"exit_reason\":\"%s\"}",
            IntegerToString(ticket), JsonEscape(sym),
            (dtype == DEAL_TYPE_BUY ? "BUY" : "SELL"),
            vol, FmtPrice(sym, entry), FmtPrice(sym, exit),
            (ot > 0 ? IsoUtc(ot) : ""), IsoUtc(ct),
            gross, exit_reason);
         closed_count++;
      }
   }

   string heartbeat = BuildHeartbeat(syms);
   string snapshot  = BuildSnapshot(open_json, closed_json);

   WriteLocalFile(HEARTBEAT_FILE, heartbeat);
   WriteLocalFile(SNAPSHOT_FILE, snapshot);

   if(InpUploadToGithub && InpGithubToken != "")
   {
      int c1 = GithubPutFile("data/mt5_live.json", snapshot);
      int c2 = GithubPutFile("data/mt5_bridge_heartbeat.json", heartbeat);
      Print("StockSystemBridge: published ", open_count, " open, ",
            closed_count, " closed — GitHub snapshot HTTP ", c1,
            ", heartbeat HTTP ", c2);
   }
   else
   {
      Print("StockSystemBridge: published ", open_count, " open, ",
            closed_count, " closed — local files only "
            "(no GitHub token set, dashboard cannot see them yet)");
   }
}

//+------------------------------------------------------------------+
//| Expert Advisor entry points                                      |
//+------------------------------------------------------------------+
int OnInit()
{
   EventSetTimer(InpIntervalSeconds);
   Publish();
   Print("StockSystemBridge started — publishing every ",
         InpIntervalSeconds, "s to ",
         (InpUploadToGithub && InpGithubToken != "")
            ? "GitHub + local files" : "local files only");
   return(INIT_SUCCEEDED);
}

void OnDeinit(const int reason)
{
   EventKillTimer();
}

void OnTimer()
{
   Publish();
}

void OnTick()
{
   // Nothing here — the timer does the publishing, so the EA
   // works even on a quiet chart with no new ticks.
}
//+------------------------------------------------------------------+
