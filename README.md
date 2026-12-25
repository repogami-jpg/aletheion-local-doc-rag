<div align="center">

# 📚 Aletheion Local Doc Q&A (RAG)

**英語の仕様書・論文・マニュアルをローカル翻訳して SQLite に蓄積し、横断検索と「根拠引用付き Q&A」ができる自分専用の知識ベース**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Storage](https://img.shields.io/badge/Search-SQLite-a78bfa)
![License](https://img.shields.io/badge/License-MIT-22c55e)

[English README](README.en.md)

<br/>

![Demo](docs/real_demo.gif)

</div>

---

## ✨ 特徴

- **登録時に自動日本語翻訳**: 英語ドキュメントを読み込むだけで、翻訳＆保存を一括実行。
- **SQLite 横断検索**: タイトル・原文・訳文・タグを高速に検索。
- **根拠引用付き Q&A**: 回答に `[1]`, `[2]` の引用元番号を明記し、ハルシネーションを抑制。
- **完全ローカル＆軽量**: 重いベクトルDBの構築不要。単一の SQLite ファイルで管理。

## 🚀 クイックスタート

### 1 クリック起動（Windows）
```text
run_all.bat
```

### 基本ワークフロー
1. **「1. 文書を登録」タブ** で `.txt` / `.md` を読み込み、知識ベースへ登録。
2. **「2. 検索・引用付き質問」タブ** でキーワード検索または自然言語で質問。

## 🔧 動作要件

- **OS**: Windows 10 / 11
- **Python**: 3.10 以上
- **バックエンド**: Aletheion Suite Core Server (`http://127.0.0.1:8080`)
- **ローカル LLM**: PLaMo-3 (`:5001`) または Gemma-4 (`:5002`)

## 🗺 ロードマップ

- [x] 文書登録・自動翻訳・SQLite 保存
- [x] 横断検索・根拠引用付き Q&A GUI
- [ ] PDF 直接読み込み・チャンク分割
- [ ] ハイブリッド検索（BM25 + 埋め込みベクトル）
- [ ] 配布用スタンドアロン `.exe` パッケージ

## 📄 ライセンス

MIT License
