# PocketFluor

MCP経由でオートフォーカスを呼び出し、合成画像の鮮明度を比較するPC実演です。Z軸の位置を9点探索し、最も鮮明な位置に戻って画像を保存します。

1. リポジトリをダウンロードして展開し、そのフォルダーでターミナルを開きます。
2. [uv](https://docs.astral.sh/uv/getting-started/installation/) をインストールし、`uv run --script examples/check_focus.py --output runs` を実行します。PC、ブラウザー、Python環境で再現できます。初回は依存パッケージの取得にインターネット接続が必要です。
3. 手元にコピーした [再生画面](../demo/replay.html) を開き、右上の **日本語** を選びます。「実行記録を読み込む」から `runs/focus-…/run.json` を開き、「探索を再生」を押します。
4. 認証済みのCodex CLIが入っているWindowsでは、PowerShell 7で `./examples/run_llm_demo.ps1` を実行すると、LLMがMCP経由で同じ処理を呼び出せます。

[実演動画](../demo/autofocus.mp4) · [LLM実行ログ](../demo/evidence/mcp-llm.json) · [購入とPCBWay発注](SOURCING.md) · [英語READMEとテスト手順](../README.md)
