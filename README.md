# Summary

The Bodo Dependency Treebank (BDT) is the first Universal Dependencies treebank for Bodo (बरʼ), a Sino-Tibetan language of Assam, India, written in Devanagari. It contains 2,569 sentences (38,760 words) from the Bodo part of the IN22 benchmark: everyday conversations and general-domain text.


# Introduction

This treebank was built to give Bodo a syntactically annotated resource that follows Universal Dependencies.

**Source text.** All sentences are taken from the Bodo (brx) portion of IN22 (AI4Bharat), released under CC BY 4.0:

* IN22-Conv: 44 conversations on everyday topics, kept whole and in their original order;
* IN22-Gen: general-domain sentences (news, Wikipedia-style and other web text).

IN22 is an n-way parallel benchmark translated from English: the IN22-Gen sentences were selected from English sources, and the IN22-Conv dialogues were written in English by annotators from topic prompts (they are not transcribed speech). All Bodo text in this treebank is therefore professional human translation from English.

**Annotation.** Every sentence was first pre-annotated automatically: by a rule-based pass that uses a Bodo lexicon and morphological analyser, and in later rounds by a UDPipe model trained on the gold data available at the time. Each sentence was then reviewed and manually corrected by me, in rounds, and a written log of decisions was kept so that the same construction is annotated the same way throughout. Most lemmas follow the main-entry spelling of the Bodo lexicon; some keep a variant spelling used in the text.

**Main annotation choices.**

* Tokenization follows the written words. Case endings, verbal suffixes and focus particles are kept inside the word and are represented as features; the particles are marked with the language-specific feature `Clitic` (for example `Clitic=Bw` for -बो "also, even"). The only multiword tokens are the complementiser दि when it is written joined to the word before it.
* Light-verb constructions with खालाम "do, make" and similar verbs are annotated as `compound:lvc`; reduplication is annotated as `compound:redup`.
* दं "exist, be (there)" is treated as a defective verb: it is tagged VERB as a predicate and AUX only in its auxiliary use. Its negative counterpart गैया is tagged VERB with `Polarity=Neg`. In clauses without a copula, tense, mood and particles are annotated on the predicate word.
* AUX is reserved for दं, था, जा and खा.
* Subjects of passive clauses (formed with the auxiliary जा) are annotated as `nsubj:pass` or `csubj:pass`.

Further details are given on the Bodo language page of the UD documentation.

**Split.** The data are split by the UD rules for treebanks of this size. At least 10,000 words are assigned to test, 10% of the rest to dev, and the remainder to train. Conversations are never divided between parts, and conversations and general-domain sentences are distributed over test and dev in proportion. The split is fixed: data added in later releases will be assigned to train or dev, and test will not be changed.

| part  | sentences | words  |
|-------|-----------|--------|
| train | 1,676     | 25,242 |
| dev   | 205       | 2,957  |
| test  | 688       | 10,561 |


# Acknowledgments

The source sentences are taken from IN22, created by AI4Bharat and released under CC BY 4.0. Thanks are due to AI4Bharat for making Bodo text openly available, and to Dan Zeman for his help in bringing Bodo into Universal Dependencies.

## References

* Jay Gala, Pranjal A. Chitale, Raghavan AK, Varun Gumma, Sumanth Doddapaneni, Aswanth Kumar, Janki Nawale, Anupama Sujatha, Ratish Puduppully, Vivek Raghavan, Pratyush Kumar, Mitesh M. Khapra, Raj Dabre, Anoop Kunchukuttan. 2023. IndicTrans2: Towards High-Quality and Accessible Machine Translation Models for all 22 Scheduled Indian Languages. Transactions on Machine Learning Research.


# Changelog

* 2027-05-15 v2.20
  * Initial release in Universal Dependencies.


<pre>
=== Machine-readable metadata (DO NOT REMOVE!) ================================
Data available since: UD v2.20
License: CC BY-SA 4.0
Includes text: yes
Parallel: no
Genre: spoken news nonfiction wiki
Lemmas: manual native
UPOS: manual native
XPOS: not available
Features: manual native
Relations: manual native
Contributors: Gayary, Dhruba J.
Contributing: here
Contact: dhrubajgayary@gmail.com
===============================================================================
</pre>
