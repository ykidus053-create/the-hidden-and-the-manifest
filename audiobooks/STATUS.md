# Grade 11 Q2 final exam audiobooks - status (rebuilt 2026-11-29 after a sandbox reset wiped every unpushed file)

## What the user asked for
- Audiobook narrations of the Grade 11 textbooks for the 2nd quarter final exam, ONE MP3 per subject, delivered as download links (repo branch; Gmail attachments are too small).
- Exam ranges: Chemistry p1-143, Biology p1-141, Agriculture p1-100, ICT p1-79, Web Design p1-339.
- DEPTH STANDARD (user correction; condensed narration was rejected): full detail - leave out only review questions, activities and other non-content; speak every detail and term of the content.
- One file per subject, not split into parts.
- Chemistry (verbatim): "until u finish chemsistry dont send it once u finish it combine it 1 up to 143 in a single file cleanly" -> DONE, delivered 2026-11-28 (commit 7efa497).
- Web Design (verbatim, 2026-11-29, with the PDF upload): "here first this then i will give u the next range then another after u finish u merge it all then done"
  -> narrate the uploaded range first; the user then uploads the next range, then another; when everything is narrated, merge it all into one file.
  No partial Web Design delivery is asked for; the published summary file stays until the merged file replaces it.
- After Web Design the earlier plan had redo rounds in full detail (Agriculture p68-100, ICT p37-79, Biology p107-141, Biology p73-106). The user's "then done" may mean these are no longer wanted - ask when Web Design is finished.
- A reply "continue" = the next round.

## Published (branch arena/a6cf8a54-the-hidden-and-the-manifest, public repo; audiobooks/final/)
Chemistry-G11-Q2FE-pages-1-143.mp3 (2:10:13, complete) | Biology-...-pages-1-141.mp3 (1:32:36) | Agriculture-...-pages-1-100.mp3 (1:38:57) | ICT-...-pages-1-79.mp3 (0:49:06) |
WebDesign-G11-Q2FE-pages-1-339.mp3 (0:40:10, mostly a summary, to be replaced) | README.md, manifest.json (segments, chapters, frame counts), notes/ (two Chemistry notes files).
Link pattern: https://github.com/ykidus053-create/the-hidden-and-the-manifest/raw/refs/heads/arena/a6cf8a54-the-hidden-and-the-manifest/audiobooks/final/<file>
Gmail links draft (not sent): r-6695795915449681712.

## IMPORTANT - durability
- On 2026-11-29 the sandbox came back as a fresh clone at the base commit: STATUS.md, text/, tools/ and audio/ (all untracked until then) were LOST. Only what had been pushed survived.
- From now on: commit and push tools/, STATUS.md, scripts and round clips at the end of EVERY turn. At the start of every turn: git fetch origin <branch> && git merge --ff-only FETCH_HEAD.
- Kept OUT of the public branch (.gitignore): text/sources/ (extracted page text of the textbook) and the PDFs. The user asked for audio links, not for the book text to be published.
- The uploaded PDFs live only in /tmp/arena-coding-uploads (gone after a reset). A private copy is kept as a Gmail draft attachment (see Web Design section); if it cannot be fetched back, ask the user to upload again.
- After a reset reinstall: pip install --break-system-packages pymupdf numpy imageio-ffmpeg pywhispercpp pocketsphinx

## Web Design from the real textbook - IN PROGRESS
Source: "Web Design and Development, Student Module, Grade 11" (FDRE Ministry of Education, 2024). Modules: I Operate Personal Computer p1; II Access and Analyze Online Information p77;
III Develop Professional Ethics p261; IV Build Web Pages Using HTML5 p313; V Integrate CSS p449; VI Apply interactivity p572; VII Basic Kaizen p664. Exam range = p1-339.
Uploaded so far: grade11_web-1-90.pdf = 90 PDF pages = front matter + PRINTED pages 1-79 (pdf index = printed + 8 up to p76; two unnumbered pages; then printed + 10 for p77-79).
Second upload (2026-11-29): grade11_web-90-130.pdf = 41 PDF pages = PRINTED pages 79-119 (pdf index = printed - 79; p79 overlaps the first upload). Text: text/sources/WebDesign-printed-p079-119.txt (git-ignored; rebuild with tools/wd_extract.py). Private copy: Gmail draft r5021335360246485661 (message id 1a2272c44b8c02d2, attachment, not sent). Layout: 1.1 Internet p78-88 (Self-check 1-1 p88); 1.2 World Wide Web from p89; 1.3 Websites from p103; Unit 1 summary and review questions p107-109; Unit 2 Web Browsers from p110. Pages with pictures: 88 (icon only), 91, 93, 94, 95, 97-104, 106, 111-113, 115-119 - render and look at each before writing.
(A second upload, the studocu "WD Module 1" PDF, has the same text for printed p1-67.)
Private copy of grade11_web-1-90.pdf: Gmail draft r4382294176473591652 (message id 1a2268ef2944a5cc, attachment, not sent). After a reset: get_message_text on that message for the attachment id, then get_attachment; if the content cannot be brought into the sandbox, ask the user to upload the PDF again. Extract with tools/wd_extract.py -> text/sources/WebDesign-printed-p001-079.txt (115,318 chars for p1-79).
Module I layout: p1 module description; Unit 1 p2-11 (review questions p11); Unit 2 p12-39 (summary p36, review p37-38, practical p39); Unit 3 p40-58 (summary p56, review p56-58);
Unit 4 p59-70 (summary p68, review p68-70); p71-75 answer key to the self-checks (not read); p76 references (not read); Module II from p77.
Not read: module instructions, unit coverage and learning-outcome lists, "Dear learners" prompts, self-checks, class work, discussions, practical work, unit review questions, answer keys, references.
Figures: render the page (pymupdf get_pixmap(dpi=70).save(png)) and look at it with read_file; describe each figure in its own sentence.

| Round | Clips | Printed pages | Sentences | Length | State |
|---|---|---|---|---|---|
| 1 | audio/WebDesign-real/round-01/WDR01-01..10.mp3 | p1 to p8, end of section 1.2.2 Back-end development | 92 | 13:26 (806.2 s) | recorded and checked 2026-11-29 |
| 2 | audio/WebDesign-real/round-02/WDR02-01..10.mp3 | section 1.2.3 (p8) to the Unit 1 summary (p10); Unit 2 p12 to non-removable storage on p18 | 106 | 14:32 (872.1 s) | recorded, checked, and repaired 2026-11-29: figure numbers 2.1.4 (clip 8) and 2.1.7 (clip 10) replaced by re-takes; those two clips are 64 kb/s |
| 3 | audio/WebDesign-real/round-03/WDR03-01..10.mp3 | input devices (p18) to the end of section 2.2.2 Computer ports and cables (p27) | 110 | 14:52 (892.4 s) | recorded and checked 2026-11-29 (re-takes cut off clips 5 and 9); one spot with mixed evidence ("1965 to 1970", clip 2) - see round-03/_round-notes.txt |
| 4 | audio/WebDesign-real/round-04/WDR04-01..10.mp3 | section 2.3 Safe Work Conditions and Procedures (p27 bottom) to guideline four of 2.4.1 Proper Disposal Procedures (end of p35) | 102 | 14:52 (892.6 s) | recorded and checked 2026-11-29; nothing to repair |
| 5 | audio/WebDesign-real/round-05/WDR05-01..10.mp3 | p36 (disposal guidelines five to eight, Unit 2 summary); Unit 3 from p40 to the seventh application software type at the end of p49 | 104 | 14:38 (878.6 s) | recorded, checked, and repaired 2026-11-29: section numbers 3.1.1 (clip 2) and 3.1.2 (clip 4) replaced by re-takes; those two clips are 64 kb/s |
| 6 | audio/WebDesign-real/round-06/WDR06-01..10.mp3 | p50 (last three application software types, 3.2.2) to the end of section 4.2 Desktop Environment on p61; includes the Unit 3 summary (p56) and the start of Unit 4 (p59) | 106 | 14:45 (885.0 s) | recorded and checked 2026-11-29 (re-takes cut off clips 4 and 8); nothing to repair |
| 7 | audio/WebDesign-real/round-07/WDR07-01..10.mp3 | Module I p61 (section 4.3) to the Unit 4 summary on p68; Module II p77-79 (module description, Unit 1 overview, 1.1, 1.1.1, Figure 1.1, heading and first sentence of 1.1.2). FINISHES the uploaded PDF | 104 | 12:50 (770.1 s) | recorded and checked 2026-11-29; a 3 s pause in clip 10 trimmed (clip is 64 kb/s); sound-alike shortcut letters unconfirmed; nothing to repair |
| 8 | audio/WebDesign-real/round-08/WDR08-01..10.mp3 | Module II: 1.1.2 History of the Internet from the ARPANET sentence (p79 bottom / p80), 1.1.3 How the Internet Works, 1.1.4 Applications of the Internet (to p88), 1.2 and 1.2.1 on p89 | 96 | 14:22 (862.2 s) | recorded and checked 2026-11-29; a 2.45 s pause in clip 2 trimmed (clip is 64 kb/s); the opener Page 80 cannot be told from Page 18 by the tool; nothing to repair |
| 9 | audio/WebDesign-real/round-09/WDR09-01..10.mp3 | 1.2.2 The Internet VS The World Wide Web (lower p89) to the first three URL parts at the end of p99 (1.2.3, 1.2.4, 1.2.4.1-1.2.4.5; Figures 1.2-1.5) | 90 | 14:04 (844.7 s) | recorded and checked 2026-11-29; two numbers not separable by the tool (192.0.2.1, port 80); nothing to repair |
| 10 | - | starts with the 18 sentences already written in text/WebDesign-real-scripts/round-10/_sentences.py (p100 top-level domain to the end of section 1.2 on p102). Then 1.3 Introduction to Websites from p103 (figure number 1.6 is used twice in the book: URL structure on p102 and the example website on p103), Unit 1 summary p107; skip the Unit 1 review questions p107-109; Unit 2 Web Browsers from p110. Pictures on p103, 104, 106, 111-113, 115-119: look first. No pending re-takes. | - | - | NEXT |

Round 1 check: all 10 clips decode without warnings, MP3 mono 24 kHz 32 kb/s, 15.8-16.2 chars/s, loudness 68.9-69.8 dB. pocketsphinx forced alignment: every word of every sentence placed, in order
(text/WebDesign-real-scripts/round-01/_align.json has sentence start / end times per clip). Page and section numbers confirmed by free recognition (pages 1-8; 1.1, 1.2, 1.2.1, 1.2.2; 100 / 24 / 76).
NOT confirmed (forced alignment cannot tell): pronunciation of Vue J S, jQuery, Jango, Laravel, Postgres Q L, Mongo D B, Engine X.
Running total after round 9: 128:23 of audio (7703.9 s = 2 h 8 min), printed p1-99. The second upload reaches p119: about 2 more rounds for it. Estimate for p100-339: about 19 more rounds.

Wording convention from round 7 on: RETELL the pages in the narrator's own sentences - keep every heading, page marker, step, list item, number, name and shortcut, quote short definitions where the exact words matter, describe pictures from the page image, and do not read the book's sentences word for word. Rounds 1-6 follow the printed wording more closely.
Shortcut keys in scripts: write Control, Alt, Shift, Escape in full, F 4 with a space, "the letter A", and add "V as in Victor" / "Z as in zebra" for sound-alike letters; always name the key together with what it does.

Superseded original clips (before the splices of rounds 2/3 and 5/6) were removed from the working tree in the round-6 turn to keep the folder small; they are in git history at commit 0c6c2eb under audio/WebDesign-real/round-0N/superseded/.
Size watch: the audiobooks folder is about 126 MiB (final/ about 104 MB, Web Design round clips about 25 MB). The turn-end snapshot is capped at roughly 128 MB, so later rounds may no longer fit into it; everything is pushed each turn and the push is the durable copy. If space is needed: the old summary file final/WebDesign-G11-Q2FE-pages-1-339.mp3 (12 MB) can go once the user agrees, since the new narration replaces it.

Voice: voice_id "voice-00" (accepted without a new audition on 2026-11-29).
Final merge (when all ranges are narrated): ffmpeg concat demuxer, -c copy, ID3 chapters from an FFMETADATA file; replace WebDesign-G11-Q2FE-pages-1-339.mp3; rebuild README.md / manifest.json entries
for Web Design (the generator make_readme.py was lost in the reset - edit README.md and manifest.json directly or rewrite the generator).

## Tools (audiobooks/tools/)
- pack_dp.py <all_sentences.py> <round dir> <prefix> 10 1500 [--rest <next round _sentences.py>] [--stop-before <index>] [--retakes <_patch-list.json>] (--retakes appends every pending re-take as the last sentence of one clip, page 0, and records clip / sentence index in _plan.json): takes the longest prefix of S that fits into 10 clips of at most 1,500 chars (or stops before the given sentence), splits it as evenly as possible, writes _sentences.py, _plan.json and the clip texts, and writes the sentences that did not fit to --rest. Fits about 14,300 chars per round (pack.py only about 13,900). Write ALL sentences of the next pages into round-NN/_content.py (S = [...], optional HEAD comment) and let the tool cut.
- trim_pause.py <clip.mp3> [--max 2.0] [--keep 1.3] [--apply]: reports pauses longer than --max inside a clip and, with --apply, cuts each down to --keep seconds (8 ms fades, clip re-encoded at 64 kb/s). Run it without --apply over every clip of a round; after --apply re-decode the clip to /tmp/asr/wav and re-run ps_align.py.
- splice_retake.py <target.mp3> <old start> <old end> <carrier.mp3> <retake start> [--apply]: replaces a sentence by a re-take spoken as the LAST sentence of a later clip (snaps to pauses, 8 ms fades, target re-encoded at 64 kb/s, carrier cut losslessly, originals to superseded/). Run without --apply first. Afterwards remove the re-take sentences from that round's _sentences.py / _plan.json (keep the as-recorded copies).
- wd_extract.py <pdf> <out.txt>: one text block per printed page.
- pack.py <_sentences.py> <out dir> <prefix> [N] [LIMIT]: sentences -> N clips of <= LIMIT chars, cut only between sentences; writes <prefix>-NN.txt and _plan.json.
- ps_align.py <scripts dir> <raw dir> <prefix> <_sentences.py>: pocketsphinx forced alignment per clip; flags sentences whose speed is off. Needs 16 kHz s16le .raw files (ffmpeg -f s16le -ar 16000 -ac 1).
- Number checks that worked in round 2: a tight JSGF grammar ("figure <digit> [point] <digit> [point] <digit>") over the first 3-4 s of the sentence, and forced-alignment SCORES of alternative readings over the same window (the true reading scores highest when it is clearly spoken). The sentence end in _align.json can be too early for the last sentence words - use the start of the next sentence as the window end.
- Packing with re-takes: see how round 3 was built (text/WebDesign-real-scripts/round-03/_content.py + the packing code in git history of that turn): content is packed into 10 clips while two clips (never the last) reserve room, and each re-take is appended as the last sentence of its clip.
- ps_align.py was fixed in the round-5 turn (numbers spoken as several words no longer drop the last words of a sentence; years are aligned as spoken). Slow flags on "Page N. Section ..." headings are normal.
- A sentence flagged as too fast by ps_align.py is usually a border artefact (a word missing from the dictionary, or shifted sentence borders): measure the sentence between the surrounding pauses (energy below 3.5 % of the 95th percentile for 0.15 s or more) before judging.
- Words missing from the pocketsphinx dictionary block whole-sentence grammars: write a copy of cmudict-en-us.dict with extra lines (word + phonemes, e.g. "taskbar T AE S K B AA R") and pass it as dict= (round 7 used /tmp/asr/dict-ext.dict).
- Single letters: M, S, X, Y, I, U, L, F, R are recognised reliably in a forced choice; E, C, V, Z, B, D, G, P, T (and A against "eight") are not - report them as unconfirmed.
- A pause of more than about 2 s inside a clip: decode at 24 kHz, remove the middle of the pause so that about 1.3 s remain, 8 ms fades, re-encode with libmp3lame at 64 kb/s (done for WDR07-10), then re-align that clip.
- Numbers inside a sentence: first use (a) free number-word recognition - a grammar of the sentence's own words with a loop over number words (zero ... ninety, hundred, and, dot, point) at the number's place - and (b) whole-sentence alignment scores of alternative readings. Narrow windows around the number gave false alarms in round 8 (Windows 98, address numbers).
- The voice reads numbers in dotted addresses the short way (172 -> one seventy-two, 206 -> two oh six, 168 -> one sixty-eight); grammars must allow that.
- eighty / eighteen in a page opener with no digit after it cannot be separated (scores tie); compare the word length with other openers (eighty: 0.18-0.35 s).
- thirty / thirteen, and a section number followed by a title: always test with a grammar that contains the following two to four words ("page ( thirty | thirteen ) repeats the heading"), never with a bare number at the end of the grammar.
- seventy / seventeen and similar pairs: a free grammar without the following words is unreliable; use a forced choice that includes the next two or three words.
- ps_numbers.py (same args): free recognition of the number words in page / section markers. A window that cuts a word returns None - retry with other window lengths.
- whisper: NOT available since the reset. Every ggml model found on GitHub by code search is a Git LFS pointer (133 bytes) and LFS downloads are refused for this token; code search allows about 10 requests a minute.
  Lost tools that would have to be rewritten if needed: trsegT.py / verify_global.py (whisper pieces + alignment), mp3frames.py (frame-exact MP3 cuts), chem_final.py, make_readme.py, build.py, append_round.py.

## Script conventions (voice faults learned so far)
- ASCII, one line per clip, no double quotes, <= 1,500 chars per clip, 10 clips per turn, about 16 chars/s.
- Abbreviations letter by letter with spaces (H T M L, C S S, A P I, I T). Sentences of at least 6 words; very short ones get dropped. A lone letter between commas is dropped.
- Figure / table numbers with two digits after the point must be written in words ("Figure 2 point fourteen"); three-part numbers too ("Figure 2 point 1 point 8" - "2.1.4" and "2.1.7" came out unclear in round 2); the same for SECTION numbers with three or four parts ("Section 3 point 1 point 1" - "3.1.1" and "3.1.2" came out unclear in round 5); two-part numbers ("Section 3.2") are fine as digits; decimals in words; page markers inside full sentences and always re-checked.
- "draught" -> write "draft". Lists of short formulas run together -> name the items.
- Repairs: re-record the whole sentence at the end of a clip of the next round, splice it in at PCM level inside pauses, re-encode that clip at 64 kb/s, cut the carrier clip losslessly.

## Other Gmail drafts (none sent)
Older per-round drafts for Agriculture, Chemistry, Biology, ICT and Web Design exist in the user's mailbox; their ids were listed in the lost STATUS.md. The links draft above is the current one.
