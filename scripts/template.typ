// Template for the 1560 Geneva Bible, modern spelling. Phone-sized pages.
#let accent = rgb("#7a2e1d")
#let gray = luma(120)
#set document(title: "The Geneva Bible (1560), modern spelling", author: "Translated by William Whittingham and others; Geneva, 1560")
#set text(font: "Liberation Serif", size: 11pt, lang: "en", hyphenate: true)
#set par(justify: true, leading: 0.5em, spacing: 0.55em)
#let gp = text(fill: gray, size: 0.9em)[\[…\]]

#let running = context {
  let pg = here().page()
  let after = query(selector(<chap>).after(here()))
  let m = if after.len() > 0 and after.first().location().page() == pg { after.first() } else {
    let b = query(selector(<chap>).before(here()))
    if b.len() > 0 { b.last() } else { none }
  }
  if m != none and m.value.b != "" {
    set text(size: 8.5pt, fill: gray)
    grid(columns: (1fr, auto), align(left, smallcaps(m.value.b)), align(right, m.value.c))
    v(-0.6em)
    line(length: 100%, stroke: 0.3pt + luma(190))
  }
}
#set page(width: 4in, height: 7in, margin: (x: 0.28in, top: 0.5in, bottom: 0.42in),
  header: running, header-ascent: 35%,
  footer: context { set text(size: 8pt, fill: gray); align(center, counter(page).display()) })

#show heading: set text(font: "Liberation Serif")
#show heading.where(level: 1): it => { pagebreak(weak: true); v(30%); align(center, text(size: 20pt, fill: accent, weight: "regular", smallcaps(it.body))); v(1em) }
#show heading.where(level: 2): it => align(center, text(size: 17pt, fill: accent, weight: "bold", it.body))
#show heading.where(level: 3): it => block(above: 1.1em, below: 0.5em, sticky: true, align(center, text(size: 12.5pt, weight: "bold", it.body)))

#let section(name, lbl) = {
  pagebreak(weak: true)
  [#metadata((b: "", c: "")) <chap>]
  heading(level: 1, outlined: true, bookmarked: true)[#lbl#name]
}
#let book(name, lbl) = {
  pagebreak(weak: true)
  [#metadata((b: name, c: "")) <chap>]
  v(0.6em)
  heading(level: 2, outlined: true, bookmarked: true)[#lbl#name]
}
#let btitle(body) = align(center, block(below: 0.8em, text(size: 10pt, style: "italic", fill: gray, body)))
#let arghead() = align(center, block(above: 0.6em, below: 0.4em, text(size: 9.5pt, tracking: 0.08em, smallcaps[The Argument])))
#let argp(body) = block(text(size: 10pt, body))
#let chap(bname, c, title, lbl, single: false) = {
  [#metadata((b: bname, c: if single { "" } else { str(c) })) <chap>]
  if single { lbl } else {
    heading(level: 3, outlined: false, bookmarked: true)[#lbl#title]
  }
}
#let summ(body) = block(above: 0.3em, below: 0.6em, inset: (x: 0.6em), text(size: 9.5pt, style: "italic", body))
#let ptitle(body) = block(above: 0.4em, below: 0.4em, align(center, text(size: 9.5pt, style: "italic", body)))
#let extra(body) = block(above: 0.6em, align(center, text(size: 9.5pt, style: "italic", body)))
#let vs(n, body) = par(justify: true)[#text(size: 7.5pt, weight: "bold", fill: accent, baseline: -0.3em)[#n]#h(0.25em)#body]
#let mk(m, target) = link(target, text(size: 7pt, fill: accent, baseline: -0.45em, style: if m.len() == 1 and m != "*" { "italic" } else { "normal" }, m))
#let notes-head() = block(above: 0.9em, below: 0.4em, sticky: true, {
  line(length: 30%, stroke: 0.4pt + luma(170)); v(-0.3em)
  text(size: 8pt, fill: gray, smallcaps[Notes])
})
#let nt(m, v, back, here-lbl, body) = block(above: 0.25em, below: 0.25em, text(size: 8.5pt, {
  here-lbl
  let mm = text(fill: accent, weight: "bold", style: if m.len() == 1 and m != "*" { "italic" } else { "normal" }, m)
  if back == none { mm } else { link(back, mm) }
  if v != "" { text(fill: gray)[ #h(0.15em)v.#v] }
  h(0.4em); body
}))
#let preface(t) = { pagebreak(weak: true); [#metadata((b: "Prefaces of 1560", c: t)) <chap>]; heading(level: 3, outlined: false, bookmarked: true, t) }
#let prefhead(body) = align(center, block(text(size: 10pt, style: "italic", body)))
#let prefp(body) = block(text(size: 10pt, body))

#let title-page() = {
  set page(header: none, footer: none)
  v(18%)
  align(center)[
    #text(size: 11pt, tracking: 0.1em)[THE]\
    #text(size: 26pt, fill: accent)[Geneva Bible]\
    #v(0.4em)
    #text(size: 12pt, style: "italic")[The Bible and Holy Scriptures contained in the Old and New Testament]\
    #v(1.2em)
    #text(size: 10pt)[The first edition of 1560 \ with the Apocrypha, the arguments, \ the chapter summaries, the marginal notes \ and the cross-references]
    #v(1.6em)
    #text(size: 10pt, fill: gray)[Modern spelling, original words]
    #v(1fr)
    #text(size: 9pt, style: "italic")[“Fear ye not, stand still, and behold the salvation of the Lord.” — Exod. 14:13]
    #v(1em)
    #text(size: 9pt)[At Geneva, printed by Rowland Hall, 1560]
  ]
}
#let note-page(vgaps: "", sgaps: "", ngaps: "", notes: "", verses: "") = {
  pagebreak()
  set text(size: 9.5pt)
  set par(spacing: 0.7em)
  align(center, text(size: 13pt, fill: accent)[About this edition])
  v(0.4em)
  [*Text.* This is the Geneva Bible of 1560 (Geneva: Rowland Hall; STC 2093), the first edition, from the Early English Books Online Text Creation Partnership transcription A10675 (keyed from the Huntington Library copy; released under CC0 1.0). No other edition was used. It includes every book of the 1560 Bible with its Apocrypha, the book arguments, chapter summaries, #notes marginal notes, and #verses verses.]
  parbreak()
  [*Spelling.* Only the spelling has been modernized; the words and their order are those of 1560. Rules applied: u/v and i/j as in modern use (vnto → unto, iudge → judge, Iesus → Jesus); the long s and the tilde contractions written out (vpō → upon); accent marks on names removed (Mosés → Moses); old spellings replaced with modern ones (sonne → son, shal → shall, beleue → believe, broght → brought); & → and. Old words are kept: hath, thee, ye, doth, shew, and -eth endings. Proper names keep their 1560 form unless only trivially different (so Jaakob, Salomon). Words supplied by the translators for sense stand in parentheses, as in 1560. Each change is listed in the reviewable spelling dictionary that accompanies this file.]
  parbreak()
  [*Illegible words #gp.* Where you see #gp, the transcribers could not read a word in the surviving copy. Those words are left blank, not guessed: #vgaps in the Bible text, #sgaps in the arguments, summaries and headings, and #ngaps in the marginal notes, whose tiny print suffered most.]
  parbreak()
  [*Notes.* Tap a small marker in the text to jump to its note at the end of the chapter; tap the note’s marker to jump back. #text(fill: accent, style: "italic")[a, b, c] are the study notes; #text(fill: accent)[\*] cross-references; #text(fill: accent)[†] other margin glosses, chiefly “Or,” alternative readings; #text(fill: accent)[‡] margin headings.]
  parbreak()
  [*Numbering.* Chapters and verses follow 1560, which differs from later Bibles in a few places (for example Job 38–41, Ecclesiasticus, Wisdom, and the Song of the Three Children, numbered from Daniel 3:24). The Prayer of Manasseh is printed after 2 Chronicles, as in 1560, and is unnumbered there.]
  parbreak()
  [*Reading.* Use Contents, or your reader’s bookmarks/outline, to reach any book or chapter. Most PDF readers reopen at the page where you stopped.]
}
#let contents-start() = { pagebreak(); align(center, text(size: 15pt, fill: accent)[Contents]); v(0.4em) }
#let toc-sec(name, lbl) = block(above: 1em, below: 0.5em, link(lbl, text(size: 12pt, fill: accent, smallcaps(name))))
#let toc-note(body) = block(text(size: 8.5pt, style: "italic", fill: gray, body))
#let toc-book(name, lbl, chs) = block(above: 0.55em, below: 0.3em, breakable: true, {
  link(lbl, text(size: 10.5pt, weight: "bold", name))
  linebreak()
  set par(justify: false, leading: 0.6em)
  text(size: 9pt, fill: rgb("#335"), chs)
})
