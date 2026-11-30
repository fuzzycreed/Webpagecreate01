#!/usr/bin/env python3
"""大日本帝国風テーマを日本語で表示するときの辞書（public/i18n-ja-ijp.js）を作る。

public/i18n.js の日本語（ja）の文言を、次の順で変換する。
  1. カタカナ語・英字の略語（敵性語）を、当時風の漢語に置き換える
  2. 文末などを文語調に寄せる（「ください」→「下サイ」など）
  3. ひらがなをカタカナにし、小さい「ッ」「ャ」なども大きく書く（漢字カタカナ交じり文）
  4. 新字体を旧字体にする
数や名前を埋め込む文言（関数）は、地の文だけを変換し、${...} の中身（IPアドレスなどのデータ）には触れない。
最後に、タブ名や見出しなど短い文言（下の OVERRIDES）と、手で書き直した説明文（tools/period_ja_text.py）で上書きする。

この辞書を使うときは、画面の文字を右から左へ表示する（public/app.js の periodDirection）。データや英数字まで
逆さにならないよう、文言の中の英数字と ${...} の差し込みを、双方向テキストの分離記号（U+2066 … U+2069）で囲む。
日本語の文言を直したら、このスクリプトを実行し直すこと:  python3 tools/build-period-ja.py
"""
import re, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from period_ja_text import TEXT, JS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'public' / 'i18n.js'
OUT = ROOT / 'public' / 'i18n-ja-ijp.js'

# ---------- 1. 敵性語の置き換え（長いものから順に当てる） ----------
TERMS = {
  # 英字の略語・名前（複合語を先に）
  'Google Public DNS': 'グーグル社公衆名前解決', 'Certificate Transparency': '證明書透明性',
  'IPアドレス': '電網番地', 'MACアドレス': '機器番地', 'IPv4': '第四版', 'IPv6': '第六版',
  'AS番号': '自律網番號', 'UNIX時刻': '紀元秒時刻', 'SHA-256ハッシュ': '要約値', 'QRコード': '二次元符號',
  'JSONでコピー': '構造化文字デ複寫', 'PNGで保存': '畫像デ保存', '（webdriver）': '', '（P3）': '', '（GPC / DNT）': '',
  'NetCheck': '電網檢査所', 'Cloudflare': 'クラウドフレア社', 'Google': 'グーグル社', 'JavaScript': '腳本',
  'WebRTC': '實時通信', 'WebGL': '立體描畫', 'WHOIS': '登錄照會', 'HTTP': '通信規約', 'DNS': '名前解決',
  'DKIM': '電子署名', 'DMARC': '詐稱對策方針', 'SPF': '送信元登錄', 'Base64': '六十四進符號', 'Punycode': '符號化領域名',
  'Canvas': '畫布', 'Cookie': '小札', 'STUN': '中繼照會', 'JWT': '認證札', 'URL': '所在', 'VPN': '假想專用網',
  'CDN': '配信網', 'ISP': '接續業者', 'NAT': '番地變換', 'TCP': '傳送規約', 'TLS': '暗號化通信', 'TLD': '頂級領域',
  'CPU': '演算裝置', 'GPU': '描畫演算器', 'PDF': '電子文書', 'LAN': '構內網', 'Tor': '多層祕匿網', 'MX': '郵便屆先',
  'EU': '歐洲聯合', 'OS': '基本操作系', 'ID': '識別番號', 'IP': '電網番地', 'MAC': '機器識別', 'QR': '二次元',
  # カタカナ語（複合語を先に）
  'ユーザーエージェント': '利用者代理', 'コンテンツブロッカー': '內容遮斷器', 'シークレットモード': '祕密窓',
  'テクスチャーサイズ': '紋理寸法', 'データセーバー': '資料節約', 'オンラインゲーム': '電網遊戲',
  'ループバック': '自己折返シ', 'リンクローカル': '接續局所', 'ユニークローカル': '唯一局所', 'マルチキャスト': '多點配信',
  'ブロードキャスト': '同報', 'ワイルドカード': '萬能', 'キャリアグレード': '通信事業者級', 'プライベート': '私設',
  'ネームサーバー': '名前供給機', 'ファイアウォール': '防火壁', 'フィンガープリント': '指紋', 'プラットフォーム': '基盤',
  'インターネット': '電網', 'ウェブサイト': '網頁', 'このサイト': '當所', 'ネットワーク': '電網', 'プロバイダー': '接續業者',
  'サブドメイン': '副領域名', 'プライバシー': '私事', 'プレフィックス': '接頭', 'タイムゾーン': '時間帶', 'タイムアウト': '時間切レ',
  'リダイレクト': '轉送', 'セキュリティ': '安全', 'ベンチマーク': '性能試驗', 'リクエスト': '要求', 'ステータス': '狀態',
  'パケットロス': '小包損失', 'パケット': '小包', 'スピーカー': '擴聲器', 'クライアント': '利用端末', 'リゾルバー': '名前解決器',
  'プロトコル': '通信規約', 'ビューポート': '表示域', 'シェーダー': '陰影處理', 'オーディオ': '音響', 'ストレージ': '記憶域',
  'プラグイン': '追加部品', 'ビューアー': '閲覽器', 'エンコード': '符號化', 'デコード': '復號', 'スポンサー': '後援者',
  'ブロッカー': '遮斷器', 'トラッカー': '追跡器', 'レジストラ': '登錄取次業者', 'レジストリ': '登錄所', 'セレクター': '選擇子',
  'サブネット': '副網', 'アドレス': '番地', 'ブラウザ': '閲覽器', 'ドメイン': '領域名', 'サイト': '網頁', 'ホスト': '主機',
  'メール': '郵便', 'レコード': '記錄', 'サーバー': '供給機', 'ヘッダー': '頭書', 'ポート': '接續口', 'チェック': '檢査',
  'ツール': '道具', 'サービス': '役務', 'バージョン': '版', 'テスト': '試驗', 'ローカル': '局所', 'コピー': '複寫',
  'アクセス': '接續', 'ポリシー': '方針', 'メーカー': '製造者', 'ベンダー': '製造者', 'テーマ': '意匠', 'プロキシ': '代理供給機',
  'タッチ': '觸', 'ハッシュ': '要約値', 'タイプ': '種別', 'フォーム': '書式', 'カンマ': '讀點', 'ランダム': '無作爲',
  'データ': '資料', 'コード': '符號', 'エンジン': '機關', 'スイート': '組', 'ブランド': '銘柄', 'コア': '核', 'メモリー': '記憶裝置',
  'ウィンドウ': '窓', 'ピクセル': '畫素', 'ダーク': '暗色', 'ライト': '明色', 'マウス': '鼠', 'ロケール': '地域設定',
  'フォント': '活字', 'ピア': '相手方', 'リレー': '中繼', 'エラー': '誤リ', 'ユーザー': '利用者', 'ハンドル': '識別名',
  'ノード': '節點', 'ブロック': '遮斷', 'マスク': '覆面', 'グローバル': '全世界', 'メディア': '媒體', 'マイク': '送話器',
  'カメラ': '寫眞機', 'フル': '完全', 'モバイル': '携帶電話', 'タブ': '札', 'ビデオ': '動畫', 'ドット': '點',
  'アメリカ': '米國', 'ロシア': '露西亞', 'イタリア': '伊太利', 'ドイツ': '獨逸', 'イングランド': '英國', 'ポスター': '貼紙',
  'リンク': '聯絡', 'ユニーク': '唯一',
}

# ---------- 2. 文語調への寄せ（ひらがなのうちに当てる） ----------
GRAMMAR = [
  (r'してください', 'セラレタシ'), (r'ください', '下サイ'), (r'でしょう', 'デセウ'), (r'ませんでした', 'マセナンダ'), (r'ません', 'マセヌ'),
  (r'ですが', 'ナレド'),
  (r'ていま', 'テヰマ'), (r'ている', 'テヰル'), (r'ていない', 'テヰナイ'), (r'ていて', 'テヰテ'),
  (r'ように', 'ヤウニ'), (r'ような', 'ヤウナ'), (r'できる', '出來ル'), (r'でき', '出來'),
  (r'です(?=[。）)]|$)', 'ナリ'), (r'あなた', '貴殿'), (r'(?<!こ)この', '此ノ'), (r'その', '其ノ'), (r'ほか', '他'),
]

# ---------- 4. 新字体 → 旧字体（字形がはっきり違い、一般的な字体で表示できるものだけ） ----------
_SHIN, _KYU = (
  '亜悪圧囲為医隠栄営衛駅円縁欧桜横温穏仮価画会壊懐絵拡覚学楽勧巻歓陥関観帰気偽戯拠挙狭区駆径恵掲継軽芸撃欠県険'
  '検権顕験厳広効恒黄号国黒済剤雑参賛残歯児辞湿実写釈寿収従縦渋獣粛処奨焼称証条状乗畳譲触真尽図随数声静'
  '専浅戦践銭双争捜総騒増蔵即属続体対帯滞台択沢担単団断弾遅昼虫庁聴鉄転点伝灯当党盗独届脳廃拝売発抜秘払'
  '仏併並辺変歩宝豊没毎万満黙訳薬予余与揺様来頼乱覧両緑霊齢暦歴恋労湾録応経読旧徳',
  '亞惡壓圍爲醫隱榮營衞驛圓緣歐櫻橫溫穩假價畫會壞懷繪擴覺學樂勸卷歡陷關觀歸氣僞戲據擧狹區驅徑惠揭繼輕藝擊缺縣險'
  '檢權顯驗嚴廣效恆黃號國黑濟劑雜參贊殘齒兒辭濕實寫釋壽收從縱澁獸肅處獎燒稱證條狀乘疊讓觸眞盡圖隨數聲靜'
  '專淺戰踐錢雙爭搜總騷增藏卽屬續體對帶滯臺擇澤擔單團斷彈遲晝蟲廳聽鐵轉點傳燈當黨盜獨屆腦廢拜賣發拔祕拂'
  '佛倂竝邊變步寶豐沒每萬滿默譯藥豫餘與搖樣來賴亂覽兩綠靈齡曆歷戀勞灣錄應經讀舊德')
assert len(_SHIN) == len(_KYU), '新字体と旧字体の数が合わない'
KYUJITAI = dict(zip(_SHIN, _KYU))

SMALL = str.maketrans('ァィゥェォッャュョヮヵヶ', 'アイウエオツヤユヨワカケ')

def periodize(text):
    text = text.replace('→', '←')  # 右から左へ読むので、矢印の向きも逆にする
    for k in sorted(TERMS, key=len, reverse=True):
        text = text.replace(k, TERMS[k])
    text = re.sub(r'AS(?!\d)', '自律網', text)  # 「AS13335」のような例はそのまま
    text = re.sub(r'(?<=[^\x00-\x7f]) (?=[^\x00-\x7f])', '', text)  # 英字を漢字に替えたあとに残る、和文の間の空白を詰める
    for pat, rep in GRAMMAR:
        text = re.sub(pat, rep, text)
    text = ''.join(chr(ord(c) + 0x60) if 'ぁ' <= c <= 'ゖ' else c for c in text)  # ひらがな → カタカナ
    text = text.translate(SMALL)
    return ''.join(KYUJITAI.get(c, c) for c in text)

# ---------- 英数字の分離 ----------
LRI, PDI = '\\u2066', '\\u2069'  # 書き出すJSの中では、この6文字の書き方（エスケープ）で入れる

def isolate(text):
    """地の文の中の英数字（例：8.8.8.8、speed.cloudflare.com）を、左から右のまま表示されるよう囲む。"""
    return re.sub(r'[!-~]+(?: [!-~]+)*', lambda m: LRI + m.group(0) + PDI, text)

# ---------- 文言の値（JSのコード片）から、地の文だけを変換する ----------
def convert_value(src, transform):
    """文字列とテンプレートの地の文に transform を当てる。${...} は変数などをそのまま残し、
    単純な差し込み（データ）は分離記号で囲む。差し込みの中にさらに文言がある場合は、その文言も変換する。"""
    out = []; i = 0; n = len(src)

    def skip_string(j, q):
        j += 1
        while src[j] != q:
            j += 2 if src[j] == '\\' else 1
        return j + 1

    def skip_template(j):
        j += 1
        while src[j] != '`':
            if src[j] == '\\': j += 2; continue
            if src[j:j + 2] == '${': j = skip_expr(j + 2); continue
            j += 1
        return j + 1

    def skip_expr(j):  # ${ の直後から、対応する } の次まで
        depth = 1
        while True:
            c = src[j]
            if c in "'\"": j = skip_string(j, c); continue
            if c == '`': j = skip_template(j); continue
            if c == '{': depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0: return j + 1
            j += 1

    def string(j, q):
        end = skip_string(j, q)
        out.append(q + isolate(transform(src[j + 1:end - 1])) + q)
        return end

    def template(j):
        out.append('`'); j += 1; buf = ''
        while src[j] != '`':
            c = src[j]
            if c == '\\': buf += src[j:j + 2]; j += 2; continue
            if src[j:j + 2] == '${':
                out.append(isolate(transform(buf))); buf = ''
                end = skip_expr(j + 2)
                expr = src[j + 2:end - 1]
                if any(q in expr for q in "'\"`"):
                    out.append('${' + convert_value(expr, transform) + '}')  # 中にある文言も変換する
                else:
                    out.append(LRI + '${' + expr + '}' + PDI)  # データの差し込み
                j = end; continue
            buf += c; j += 1
        out.append(isolate(transform(buf)) + '`')
        return j + 1

    while i < n:
        c = src[i]
        if c in "'\"": i = string(i, c)
        elif c == '`': i = template(i)
        else: out.append(c); i += 1
    return ''.join(out)

keep = lambda text: text  # 手で書いた文言は、変換せず分離記号だけ入れる

# ---------- 5. 手で整える文言（変換結果より優先） ----------
OVERRIDES = {
  'locale': 'ja-JP-u-ca-japanese',  # 日付を元号で表す
  'docTitle': '電網檢査所 ― 接續・閲覽器・名前解決ノ診斷',
  'tagline': '接續・閲覽器・名前解決ノ診斷', 'lang.label': '言語', 'tabs.aria': '診斷道具',
  'tab.ip': '電網番地・接續', 'tab.privacy': '私事診斷', 'tab.browser': '閲覽器', 'tab.fp': '指紋', 'tab.webrtc': '實時通信',
  'tab.dns': '名前解決ノ傳播', 'tab.lookup': '番地・領域名照會', 'tab.mail': '郵便設定', 'tab.ports': '接續口檢査',
  'tab.http': '通信規約頭書', 'tab.certs': '證明書', 'tab.tools': '道具', 'tab.speed': '回線速度',
  'group.you': '貴殿ニ就テ', 'group.lookup': '照會', 'group.more': '其ノ他',
  'theme.label': '意匠：', 'theme.mono': '白・灰色（標準）', 'theme.jp': '🇯🇵 日本風（平成）', 'theme.ijp': '📜 大日本帝國風（戰前ノ印刷物）',
  'theme.us': '🇺🇸 米國風（九〇年代）', 'theme.ru': '🇷🇺 露西亞風（二〇〇〇年代）', 'theme.ru2': '🇷🇺 露西亞風（甚ダ怪シキ）',
  'theme.su': '★ ソ聯風（構成主義ノ貼紙）', 'theme.su3': '🏛 ソ聯風（スターリン時代）', 'form.required': '此ノ欄ニ記入アリタシ。', 'theme.su2': '💾 ソ聯風（八〇年代末ノ計算所）', 'theme.cn': '🇨🇳 中華風（現代）',
  'theme.it': '🇮🇹 伊太利風（二〇〇〇年代）', 'theme.de': '🇩🇪 獨逸風（二〇〇〇年代）', 'theme.gb': '🏴󠁧󠁢󠁥󠁮󠁧󠁿 英國風（文字放送）',
  'theme.gb2': '🏴󠁧󠁢󠁥󠁮󠁧󠁿 英國風（甚ダ堅キ）',
  'go': '調ベル', 'loading': '取得中…', 'computing': '計算中…', 'searching': '照會中…', 'querying': '問合セ中…',
  'yes': '是', 'no': '否', 'none': '無シ',
  'copy.text': '文字デ複寫', 'copy.json': '構造化文字デ複寫', 'hist.label': '最近ノ照會：', 'hist.clear': '消去',
  'foot.privacy': '私事ト資料ノ取扱ヒ',
  'h.ip': '電網番地・接續情報', 'lead.ip': '當所ノ供給機ヨリ見エテヰル、貴殿ノ接續ニ關スル情報ナリ。',
  'h.privacy': '當所ヨリ見エル貴殿', 'h.browser': '閲覽器情報', 'h.fp': '指紋',
  'h.webrtc': '實時通信ノ漏洩試驗', 'h.dns': '名前解決ノ傳播檢査', 'h.lookup': '電網番地・領域名照會', 'h.mail': '郵便設定檢査',
  'h.ports': '接續口開放檢査', 'h.http': '通信規約頭書確認', 'h.certs': '證明書發行履歷', 'h.tools': '道具', 'h.speed': '回線速度ノ測定',
  'speed.start': '測定開始', 'speed.again': '再ビ測ル', 'speed.stop': '中止', 'webrtc.rerun': '再ビ試驗ス',
  # 画面に直接書いている英字の項目名（public/app.js の term()）
  'term.Do Not Track': '追跡拒否', 'term.Global Privacy Control': '私事保護信號', 'term.HDR': '高輝度表示',
  'term.Canvas': '畫布', 'term.WebGL': '立體描畫', 'term.Audio': '音響', 'term.GPU': '描畫演算器', 'term.API': '描畫規格',
  'term.WebGPU': '次世代描畫', 'term.WebRTC': '實時通信', 'term.TTL': '有效時間', 'term.CIDR': '番地範圍',
  'term.DNSSEC': '名前解決署名', 'term.WHOIS': '登錄照會', 'term.IANA ID': '登錄番號', 'term.MX': '郵便屆先',
  'term.SPF': '送信元登錄', 'term.DKIM': '電子署名', 'term.DMARC': '詐稱對策方針', 'term.MTA-STS': '暗號化強制',
  'term.TLS-RPT': '暗號化報告', 'term.BIMI': '商標表示', 'term.URL': '所在', 'term.OUI': '製造者番號',
  # 通信規約頭書の評価は、A〜F の代わりに甲乙丙丁戊で表す
  'term.grade A': '甲', 'term.grade B': '乙', 'term.grade C': '丙', 'term.grade D': '丁', 'term.grade F': '戊',
}

def main():
    s = SRC.read_text()
    a = s.index('\n  ja: {'); b = s.index('\n  },', a)
    entries = {}
    for line in s[a:b].split('\n'):
        m = re.match(r"\s+(?:'([^']+)'|([A-Za-z]+)):\s*(.*),$", line)
        if m: entries[m.group(1) or m.group(2)] = convert_value(m.group(3), periodize)
    for k, v in OVERRIDES.items():
        entries[k] = json.dumps(v, ensure_ascii=False) if k == 'locale' else convert_value(json.dumps(v, ensure_ascii=False), keep)
    for k, v in TEXT.items():
        if k not in entries: raise KeyError(f'{k} は日本語の辞書にない')
        entries[k] = convert_value(v if isinstance(v, JS) else json.dumps(v, ensure_ascii=False), keep)
    lines = [f"  {json.dumps(k, ensure_ascii=False)}: {v}," for k, v in entries.items()]
    OUT.write_text(
        "// 自動生成ファイル。直接編集しないこと（tools/build-period-ja.py で作り直す）。\n"
        "// 大日本帝国風テーマを日本語で表示するときの辞書：漢字カタカナ交じりの文語調、旧字体、敵性語なし。\n"
        "import { I18N } from './i18n.js';\n\n"
        "I18N['ja-ijp'] = {\n" + '\n'.join(lines) + "\n};\n")
    print(f'wrote {OUT.relative_to(ROOT)} ({len(entries)} entries)')

if __name__ == '__main__':
    main()
