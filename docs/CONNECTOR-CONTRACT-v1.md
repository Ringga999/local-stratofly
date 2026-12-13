# CONNECTOR-CONTRACT v1 (Sesi 1)

Status: HIDUP untuk lapis baca (v2 connectors + MCP + UI). Lapis tulis/OAuth = sketsa v2 (lane Jan-2027 / Stellar window).
Sumber: jurnal 2026-12-06 sesi 2 bab 9 (kontrak awal), jurnal 2026-12-10 sesi 1 bab 6 (arsitektur final), probe 10 Des.

## 1. Tujuan
Connector = jembatan standar antar engine dan dunia luar (chain, sosial, docs, browser, repo, desain) dengan satu kontrak adapter,
satu sumber kebenaran fungsi, dan jejak audit untuk setiap interaksi.

## 2. Kontrak adapter (wajib untuk setiap platform)
- `capabilities()` -> scope yang didukung; Guide menampilkan ✓/✗ dari sini, bukan dari teks statis.
- `dryrun(payload)` -> default `simulate=True`; hasil berlabel SIMULATED.
- `execute(approval_id)` -> HANYA lewat approval queue; idempoten; disabled di v1/v2 baca.
- `rate_limit()` -> min interval + cache TTL; throttle sebelum setiap call jaringan.
- `audit(event)` -> mirror ke SQLite (`connector · read/write · platform · ok/err N`).
- `arm(platform)` -> opt-in eksplisit per platform; tanpa arm = refuse.
- `guard()` -> kill-switch: 403/refuse saat killed (wiring store I2 = PENDING, dicatat jujur).
- Secrets: `.env` saja; log diredaksi; tidak ada token di repo atau screenshot.

## 3. Matriks platform (keadaan 10 Des)
| Platform | Mode | Status | Catatan |
|---|---|---|---|
| hackernews | public | LIVE | firebase API |
| mastodon | public | LIVE | fallback instance (mas.to menang saat mastodon.social menolak) |
| rss | public | LIVE | rantai hnrss -> bbc -> nyt + retry |
| github | anon/pat/gh-cli | LIVE | via lib/gh.py; anon untuk repo publik |
| reddit | public | BLOCKED (jujur) | 403 Cloudflare dari jaringan ini; tidak diakali |
| telegram | token | REFUSE | lane notify ada (telegram_gateway); read = token lane |
| instagram | token | REFUSE | read+draft saja, risiko ToS tinggi; Jan-2027 |
| x / linkedin | - | REJECTED FOREVER | scraping dilarang kontrak; official API only |

## 4. Lapis MCP
- Server: `lib/mcp_server.py`, stdio JSON-RPC zero-dep, protocolVersion 2024-11-05; stdout murni protokol, log ke stderr.
- Tools: `connector_list`, `connector_status`, `connector_read` — membungkus fungsi connectors yang sama (single source).
- Aturan: read-only v2; tools write hanya setelah approval-gated execute hidup (v3+).

## 5. Lapis UI
- Kartu sosial = anak native template `#teleGrid` (bukan suntikan); handler delegasi idempoten terhadap re-render.
- State penting hidup di luar DOM: `__sfDraft` (input) + `__sfReadLast` (hasil read); re-hydrate pre-paint di sync observer.
- Skip-render bila html telemetry tidak berubah; layout 12-kolom (4x span3 + 3x span4); media <=900px reset span.
- Spesifisitas: selector id+id (`#teleGrid>#sfConnectCard`) untuk mengalahkan `#teleGrid>.tele-box`.

## 6. Lapis chain (memory page)
- Sepolia: anchor history memori (sha256 root) — live.
- Concordium: identity (1595) + ledger checkpoint hash-only (1596) — live, CHECKPOINT MATCH.
- Stellar (RENCANA, window 14-29 Des): kontrak Soroban `stratofly_anchor` (Rust) menyimpan root per agent + event;
  fallback MEMO_HASH 32-byte via payment self; verifikasi via Horizon; tx hashes/contract ID untuk juri.
  Aturan tanggal: commit Stellar >= 14 Des 2026 (only work during submission period scored).

### 6.1 Endpoint Stellar terkunci (probe 11 Des; bukti nslookup 8.8.8.8/1.1.1.1 + curl)
- HORIZON_URL default: https://horizon-testnet.stellar.org (resolve ELB stellar002-prd-horizon-testnet2; HTTP 200).
- FRIENDBOT: https://friendbot.stellar.org (HTTP 400 untuk alamat dummy = layanan hidup).
- PESIUN: horizon-testnet.stellar.net (NXDOMAIN global) -> dilarang dipakai; inilah alasan aturan configurable di bawah.
- Aturan: adapter Stellar WAJIB membaca HORIZON_URL/FRIENDBOT dari config/.env dengan default di atas; fallback chain documented (pola rss/mastodon); tidak ada hostname hardcode di kode.
- Toolchain per 11 Des: rustc/cargo/soroban/stellar-sdk belum terpasang; instalasi hanya di dalam window 14-29 Des (aturan scoring).

## 7. Kejujuran & disclosure
- Semua hasil simulate ber-chip SIMULATED; link "simulate" disebut di README/submission.
- WIP/mock wajib dinyatakan (aturan Stellar: honest WIP > polished mystery; klaim tak terkonfirmasi = not done).
- Bukti on-chain harus milik sendiri (fake/borrowed evidence = diskualifikasi).
- Satu akun platform per submission (multi-account = DQ).

## 8. Kepemilikan file & label commit (11 Des, kerja paralel sesi 2)
- Sesi 1: docs/*, lib/connectors.py, lib/mcp_server.py, lib/memory.*, contracts/stellar/*, lib/stellar_adapter.py, repo jurnal.
- Sesi 2: lib/app.html, lib/work.html, kosmetik work-side.
- lib/api_server.py = zona bersama: dump-byte dulu + koordinasi.
- Commit sesi 1 wajib berpenanda "[Sesi 1]".

## 9. Sketsa v2 (lane OAuth / write)
- OAuth authorization-code + redirect lokal + refresh; token di .env/keystore lokal, bukan localStorage.
- Write path: draft -> approval queue -> execute idempoten -> audit -> (opsional) anchor hash aksi.
- Platform prioritas: Telegram bot (risiko rendah), GitHub fine-grained PAT, Mastodon PAT; Instagram read+draft terakhir.
- Guard kill-switch ter-wire ke store I2 sebelum write path dibuka.

## 10. Open items
- Wiring kill-guard connector (store I2 terbukti ada via audit event 9 Des).
- Token lane v1 (keputusan penulis: sprint ini atau Jan-2027).
- Cleanup duplikat sfLinks/renderSfLinks (file sesi 2).
- Probe toolchain Soroban (read-only) sebelum 14 Des.


---

## 11. Update v1.1 (13 Des 2026)

*Status sesi 1: mesin tetap; katalog kemampuan + status pending disesuaikan; kerja paralel sesi 2 dihormati.*

### 11.1 Pending sesi 1 yang **ditutup oleh sesi 2** (11 Des)

| Item | Commit sesi 2 | Status kini |
|---|---|---|
| Kill-guard connector wiring ke kill store server-persisted | `d8569a1` | ✅ CLOSED (write lanes refuse saat kill aktif) |
| Duplikat `sfLinks`/`sfSave`/`renderSfLinks` di app.html | `bfaab02` | ✅ CLOSED (dedupe rapi) |

### 11.2 Fitur sesi 1 yang **baru mendarat** (13 Des)

| Fitur | Commit sesi 1 | Isi |
|---|---|---|
| Memory Browser + Forget (dua langkah) | `c74c424` + `7de5639` | Tab Browser di `/memory`, rowid-based, audit mirror `memory.forget`, payload via query-string; kejujuran: hapus lokal mengubah root Merkle, hash di chain tetap sebagai sejarah; re-anchor setelah forget untuk restore MATCH |

**Konsekuensi kontrak:** fungsi `memory.forget_entries(rowids)` kini menjadi bagian dari katalog kemampuan sesi 1. Audit event baru `system · audit · memory.forget · rows · count=N` adalah jejak jujur yang tidak bisa disembunyikan.

### 11.3 Aturan kerja paralel sesi 1 & sesi 2 (berlaku sejak 11 Des)

- **Label commit:** setiap commit sesi 1 wajib berpenanda `[Sesi 1]` dalam pesan.
- **Kepemilikan file sesi 1:** `docs/*`, `lib/connectors.py`, `lib/mcp_server.py`, `lib/memory.py`, `lib/memory.html`, `contracts/stellar/*`, `lib/stellar_adapter.py`, repo jurnal.
- **Kepemilikan file sesi 2:** `lib/app.html`, `lib/work.html`, kosmetik work-side, plugin catalog.
- **Zona bersama** `lib/api_server.py`: dump-byte dulu, anchor unik, abort-safe, commit berlabel, dicatat di jurnal.
- **Prinsip:** sesi tidak saling menginjak; bila perlu menyentuh file zona bersama, koordinasi via jurnal.

### 11.4 Status pending baru (per 13 Des)

| Item | Pemilik | Kapan |
|---|---|---|
| **Stellar S1–S5** (Soroban `stratofly_anchor` / MEMO_HASH fallback / tab Stellar di /memory / payment agent / README+video) | sesi 1 | **window 14–29 Des** (hanya kerja dalam window dinilai; toolchain kosong per probe 11 Des; endpoint `horizon-testnet.stellar.org` + `friendbot.stellar.org` sudah 200/400-alive) |
| Token lane v1 (GitHub PAT / Mastodon PAT / Telegram bot token via `.env` + MCP tools membaca akun sendiri) | sesi 1 | keputusan penulis (sprint ini atau Jan-2027) |
| OAuth popup + write approval-gated | keduanya | Jan-2027 (sesuai kontrak) |
| Concordium winner announcement | penyelenggara | judging 10–11 Des sudah lewat; pantau dashboard/Discord |

### 11.5 Pelajaran kontrak hari ini

1. **Bug body-stream dua kali baca** → payload Forget dipindah ke query-string; pelajaran: bila dispatcher mengonsumsi body, cabang route jangan baca ulang.
2. **Exact-match route vs query-string** → `startswith` bukan `==` saat payload menempel di URL.
3. **Gate sebelum commit** bukan **commit sebelum gate** — doctrine dipulihkan.
4. **Kepemilikan file = tetangga tidur nyenyak** — dua sesi bekerja paralel tanpa konflik bila batas jelas.

*Versi kontrak kini: v1.1 (13 Des 2026). Dokumen ini hidup dan akan di-update setiap kali status berubah; setiap update dicatat di jurnal sesi.*


## 10. Amendemen v1.1 (13 Des 2026, Sesi 2)

- **Kill aktif menolak semua lengan connector (termasuk read).** Saat kill-switch agen aktif, hook `_GUARD()` mengembalikan `(False, "kill-switch active: ...")` dan SEMUA panggilan connector (read, dryrun, execute) menolak dengan alasan jujur + audit `connector.refused.kill`. Perilaku resmi diverifikasi 11 Des (bukan bug); memperjuali butir guardrail §8.
- **Audit mirror plugin toggle (server-side).** Route `POST /api/plugins/toggle` kini menulis `memory.log_event(agent, "audit", "packs.on|packs.off", plugin_id, ...)` setelah persist sukses, sehingga toggle dari dashboard DAN workbench tercatat di mirror SQLite yang sama. Gagal-audit tidak memblokir toggle (try/except menelan).
- **Kepemilikan:** amendemen ini garapan Sesi 2; file kontrak tetap milik bersama dengan label commit per sesi.
