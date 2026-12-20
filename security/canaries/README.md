# security/canaries — 検出器の生存確認 (正例フィクスチャ)

## これは何か

**意図的に脆弱なコード**を置いた場所。ILO の vulnscan ゲート
(`phase-vulnscan.sh`) が PR ごとにここも走査し、**期待する finding が
出なければ「0 件 clean」ではなく「検出器が壊れている」(exit 3) と判定する**。

設計の根拠: `~/dev/harness/docs/security/SECURITY_PROGRAM_2026_10_27.md` §P1。
rk-recorder (`~/dev/rk-recorder/security/canaries/`) と同じ型。

## 絶対にやってはいけないこと

- **ここのファイルを「脆弱性を直す」つもりで修正しない。** 脆弱なままが正しい
- semgrep の allowlist / exclude にこのパスを足さない。足した瞬間に canary が
  不可視になり、検出器の故障を検知できなくなる
- **期待数 (`expected-counts.json`) を、実測せずに下げない**

## 構成

| ツール | フィクスチャ | 期待 |
|---|---|---|
| semgrep | `semgrep/flask_subprocess_injection_canary.py`<br>`semgrep/jwt_hardcoded_secret_canary.py` | ERROR severity 2 件 |

Python のフィクスチャを Tauri (Rust + React/TypeScript) プロジェクトに置いて
いるのは意図的。canary の目的は**スキャナが動いて検出すること**の証明であり、
プロジェクトの言語と一致させる必要はない。harness の vendored ルールセット
(`security/semgrep-rules/p-ci.yaml`, 160 rules) で実際に ERROR を出すことを
2026-12-20 に実測確認した組み合わせを使っている
(`semgrep --config ~/dev/harness/security/semgrep-rules/p-ci.yaml security/canaries`
→ ERROR 2 件・errors[] 0 件)。

## pre-commit / gitleaks への影響 (実測済み)

この repo は `.githooks/pre-commit` (`core.hooksPath=.githooks`) で
`gitleaks protect --staged` と独自 regex (Slack/Google/OpenAI 系トークン) を
コミット時に走らせる。canary 2 ファイルをステージして
`gitleaks protect --staged --no-banner --redact` と `.githooks/pre-commit` を
2026-12-20 に実測したところ、どちらも `no leaks found` / exit 0 で素通りした
(JWT のダミー値はプレースホルダ文字列で、gitleaks の秘密検出ルールにも
独自 regex にも一致しない)。**例外登録は不要**だった。

## 置いていないもの

- **gitleaks**: 偽の秘密をコミットするには pre-commit hook の明示的な例外が
  必要で未解決 (rk-recorder / harness 側も同じ状態)。置けないものを置いたふりは
  しない。gitleaks の生存確認は harness の週次本番スキャンに委ねる (上記の
  「pre-commit への影響」は『canary が誤検知されない』ことの確認であり、
  gitleaks 検出器自体の生存確認ではない)
- **osv-scanner**: `phase-vulnscan.sh` は依存ファイル (`package-lock.json` /
  `src-tauri/Cargo.lock` 等) が変更された PR でのみ osv-scanner を実行し、
  かつ canary ディレクトリに対する liveness チェック (`CANARY_HITS`) は
  gitleaks/semgrep の検出結果のみを対象にしている (osv-scanner 自体に canary
  を要求する設計ではない)。要求されていないものを『置いたふり』で追加しない

## 期待数が合わなくなったら

まず**ルールセットが変わったか**を疑う。semgrep のルールは harness 側で
`security/semgrep-rules/p-ci.yaml` に vendoring してピンしてあるので、
勝手に変わることはない。それでも合わない場合は、
`expected-counts.json` を書き換える前に**実測して原因を特定する**。
