# Marks and results

Four lists of marks. Each was written down and fixed before the answers it speaks about existed. This copy leaves out only what our working notes say about folders and other projects. No mark, forecast, odds or result was changed or left out. Two sets of odds were written down independently, A and B.

Words used here: a *card* is one fact with two sides, such as iron and 26. *From the front* means item to value (iron → 26), *from the back* means value to item (26 → iron). **P** is the half of all items whose cards get turned, **U** is the other half; a hash of the item's name decides, so nobody chose. A question with *two steps* asks for something about an item that is only described by its number, code or domain ("What is the chemical symbol of the element with the atomic number 97?"). All scores are single first answers.

---

## List 1: Turning the card over

Fixed on December 24, 2026, at 20:57, before the first practice. Model: Qwen3-0.6B-Base.

**Question.** The model knows *iron → 26* for sure. Asked for *26 → ?*, it's right in one case out of five. Can it teach itself the back sides of its own cards, without an answer key, and can we say beforehand how far it gets?

**Seen before** (the model without practice, single answers): atomic number from the front 91%, calling code 77%; from the back 20% and 11%. Eight solved cards of the same kind in front of the question didn't help (18% and 11%), nor did guessing and checking aloud (20%).

**Cards.** Element with atomic number and symbol; country with capital, calling code and internet domain. A card is *sure* if at least 7 of 9 answers agree and no other card of its kind has the same answer. No key is needed for that. The tables grade the exam and do nothing else.

**Arms**, equal in steps and facts, 16 lessons a step, 8 of them front cards of both halves: **front** = 8 more front cards of P; **turned** = 8 own cards of P from the back; **key** = 8 cards of P from the back, taken from the tables. LoRA rank 16, Adam 1e-4, exam after 300 and 900 steps, seed 0.

**Exam.** Wordings that no lesson has: the back in new words, the back in a small story, the front in new words, and questions with two steps.

**Forecast** for P after 900 steps, computed from the front cards and the exam of the untrained model (% right, before → after):

| card | back, new words | back, small story | two steps |
|---|---|---|---|
| atomic number | 17 → 82 | 20 → 82 | 20 → 77 |
| symbol | 70 → 89 | 41 → 87 | 76 → 79 |
| capital | 76 → 84 | 63 → 80 | – |
| calling code | 9 → 61 | 5 → 60 | 9 → 42 |
| internet domain | 30 → 33 | 24 → 27 | 17 → 22 |

Atomic numbers and calling codes together, both wordings: 11 → 68. The other half stays where it is.

| | mark | odds A | result |
|---|---|---|---|
| **T1** (main) | atomic numbers and calling codes, back, both wordings, P: turned at least 45% and at least 25 points above front | 70% | **met**: 69.9%, 56.2 points above front |
| T2 | the forecast misses the 14 cells of P by at most 12 points on average, less than "nothing changes" and "every cell gains the same" | 55% | **missed**: 15.1 points (31.9 and 26.6 for the two rivals). Only 4.1 over the ten cells without the questions with two steps |
| T3 | two steps, calling code → capital, P: turned at least 25% and at least 15 points above front | 50% | **missed**: 13%, 3 points above front |
| T4 | every card has to be turned: U, back: turned at most 8 points above front | 80% | **met**: 1.3 points below front |
| T5 | no harm: front cards in new wordings, P: turned at most 3 points below front | 65% | **met**: 72.5 against 73.2% |
| T6 | own cards are nearly as good as the table: key at most 10 points above turned | 75% | **missed**: 27 points (96.9 against 69.9%). The table has a card for all 146 elements and countries of the turned half, the model was sure of 107. On the questions about those 107 it's 98.1 against 95.3% |

**A second reading, fixed at the same time:** the untrained model with its own sure cards of that kind in front of it, shuffled, three of them already turned around as examples. If that reaches the turned arm, the finding is only "what it can look up with its notes open, it learns to say with the notes closed". It reached 37.8% against 69.9%. (These answers existed two minutes before the marks were fixed, and a part of them had been looked at. No mark depends on them.)

**What nobody expected.** After the practice the model stops in the middle of questions with two steps: number → symbol fell from 20 to 0%, symbol → number from 76 to 17%.

**Seen afterward, so not a prediction.** (1) 72 cards of P (numbers and codes) were sure from the front, and none of nine answers from the back had the right name; in new wordings the turned arm gets 94% of them, the front arm 1%. (2) The stopping isn't tied to the turned cards. Asked for the symbol of the element with a certain number, the model answers with the name of an element for 100% of the turned half and for 94% of the other half. It's the right element in 89 and 12%.

---

## List 2: The second step

Fixed on December 24, 2026, at 21:37, before the practice.

**Question.** Is there a cure for the stopping that carries over, or does every single walk have to be practiced, too?

**Arms.** *Turned* again, with the same seed, against *walk*: the same lessons plus 108 walks made from the model's own sure cards (18 elements in both directions, three wordings each; "Atomic number 70 is ytterbium, and the symbol of ytterbium is Yb"). P1: cards turned and walks practiced. P2: cards turned, never a walk. U: neither. Walks are practiced for elements only. Calling code → capital is a kind of walk that nobody practiced.

**Four ways of asking.** *Usual*: examples with one step in front. *Silent*: examples with two steps, answered in a word. *Aloud*: examples that say the step in the middle. *Begun*: the first words of the answer are given.

| | mark | odds A | odds B | result |
|---|---|---|---|---|
| **B1** (main) | usual, P2, number → symbol: walk at least 60% and at least 40 points above turned | 70% | 60% | **met**: 77%, against 0% without walks |
| **B2** (main) | usual, all of P, calling code → capital: walk at least 35% | 50%* | 35% | **missed**: 7% |
| B3 | usual: P2 at most 15 points below P1, number and symbol together | 65% | 60% | **met**: 61% against 54% |
| B4 | usual, U, number → symbol: walk at most 25% (without a turned card there's nothing to walk with) | 80% | 85% | **met**: 8% |
| B5 | single cards from the back, P, number and code: walk at most 8 points below turned | 75% | 80% | **met**: 69.2 against 69.9% |
| B6 | turned, begun, P: number → symbol at least 70%, calling code → capital at least 40% (the knowledge is there, only the habit is in the way) | 80% | 70% | **missed**: 15% and 1% |
| B7 | turned, silent, P: number → symbol at most 25% | 65% | 75% | **met**: 7% |

*Lowered to 30% in a note at 22:09, still before the practice, after the finding that the stopping spreads to a whole kind of question.

**Verdicts, fixed before.** B1 and B2: "Finishing is a skill: practiced on 18 elements, used on countries." (The first version said 36, which is the number of cards. Corrected in a note before the practice.) B1 without B2: "It carries over to other cards, not to other kinds of question." Neither, but P1 at least 60%: "Every walk needs its own practice."

**Verdict:** "It carries over to other cards, not to other kinds of question." B2 and B6 are the two marks that were missed, and B6 is the one that both sets of odds had put at 70% or more: writing the first words of the answer doesn't bring the whole way back.

A rule fixed beforehand says: if *aloud* or *begun* brings the turned arm within 10 points of the walk arm, say that a better question does it without practice. By its letter that holds for calling code → capital (14% against 7%), but there neither of the two works. For number → symbol nothing comes near (10 and 13% against 77%).

**Seen afterward, so not a prediction.** With the three examples that say the middle (*aloud*), the walk arm goes from calling code to capital in 58% of the turned half, the turned arm in 14%, the untrained model in 6%; for countries whose card wasn't turned it stays at 7%. The walk arm knows both single steps for 46 of the 86 countries, and of these it walks all 46.

**What got worse:** symbol → number in the usual form, 76% before, 17% turned, 46% walk (turned half).

---

## List 3: Facts and ways

Fixed on December 24, 2026, at 21:50, before the practice.

**Question.** Every fact had to be turned by itself. What about a way of answering? The model knows most atomic numbers, but it answers "Which element has the higher atomic number, iron or gold?" right in only 71% (75% with eight solved examples). Does a way that was practiced on some elements work on the others, and with calling codes, which no lesson mentions?

**Seen before** (untrained, eight examples in front): bare answers 75%, both numbers written out 68%, written out and compared aloud ("79 is more than 26") 99%.

**Lessons.** 537 pairs of elements of P, made from the model's own sure numbers. One pair in five is kept back. Arms: **bare** ("gold"), **numbers** ("iron is number 26, gold is number 79. So it is gold."), **aloud** (the same with "79 is more than 26." before the last sentence). 300 steps.

| | mark | odds A | odds B | result |
|---|---|---|---|---|
| **W1** (main) | aloud: at least 93% on elements that no comparison lesson mentions, and at least 80% on calling codes where the model is sure of both codes | 65% | 50% | **missed**: 97% and 68% |
| W2 | bare: at most 8 points above before on those elements | 70% | 60% | **missed**: 89% against 60% before |
| W3 | numbers: at least 85% on those elements | 50% | 50% | **met**: 98% |
| W4 | front cards: at most 3 points below before in every arm | 65% | 70% | **met**: 73.7% before; bare 83.9, numbers 83.1, aloud 73.7% |
| W5 | in other words ("which element comes later in the periodic table?"): aloud at least 85% on those elements | – | 50% | **missed**: 70% |

**Verdicts, fixed before.** W1 and W2: "Facts have to be turned one by one; a way, said aloud, travels." W1 without W2: practice alone does it, the form doesn't matter. W1 fails only on calling codes: "the way is tied to its house."

**Verdict, by the letter:** "The way is tied to its house." W1 failed only on the calling codes.

W2 was a wrong bet of both of us: practicing with the bare name as an answer is enough to compare elements that nobody compared.

**Seen afterward, so not a prediction.** The sentence above explains too little. With calling codes only 37% (numbers) and 45% (aloud) of the numbers that the model says are right, with elements 92 to 95%. The answer follows from the model's own two numbers in 132 of 158 pairs with the comparison said aloud, and in 85 of 160 without it, no better than a coin. So the comparing travels, at least when it's said aloud, and the facts don't come along. In other words ("which element comes later in the periodic table?") the spoken form is the brittle one: only in 118 of 160 pairs does the answer follow from its own numbers, with both numbers first in 158 of 160.

---

## List 4: The habit goes to school

Fixed on December 25, 2026, at 03:49, before the 1,500 problems of the practice set were asked and before a second seed was practiced.

**Question.** The lessons contain no calculation. Does practicing them change how well the model does math word problems?

**Seen before.** On 665 problems of the test set, looked at once and without any forecast: untrained 51.6%, turned 47.8%, walk 56.2%. Three comparisons at once, and nobody had foretold a gain, so it could partly have been luck.

| | mark | odds A | result |
|---|---|---|---|
| **H1** (main) | seed 0, 1,500 other problems: walk minus turned at least +3.0 points, p < .05 | 75% | **met**: +6.9 ± 1.2 (222 problems won, 119 lost) |
| **H2** (main) | the same problems: walk minus untrained at least +1.5 points, p < .05 | 50% | **met**: +4.0 ± 1.2 (186 won, 126 lost, p = 0.0008) |
| H3 | seed 1, all 2,165 problems: walk minus turned at least +3.0 | 70% | running |
| H4 | seed 1, all 2,165 problems: walk minus untrained at least +1.5 | 45% | running |
| H5 | seed 0, 1,500 other problems: the share of answers with fewer calculations than the official solution is highest after turned cards, then untrained, then walk, each step at least 1 point | 55% | **met**: 36.1, 28.7 and 23.9% |
| H6 | all 2,165 problems: walk at least 1.5 points above *plain*, an arm with 108 equally long sentences about the same cards that have no second step (added at 03:51, before the 1,500 were asked) | 45% | running |

Forecasts for the 1,500 problems: A said +3.0 for walk and −3.5 for turned, against the untrained model. B said +3.5 for walk, and +7.2 for walk minus turned. It came out as +4.0, −2.9 and +6.9.

**Sentences, fixed before.** H1 and H2: "Practicing flashcards reaches a model's math: ending early costs, walking on helps." H1 alone: "Flashcards with one-word answers make a model worse at school; a hundred lines that go one step further prevent that." H1 missed: "The difference on the first problems was luck." If H3 and H4 miss although H1 and H2 were met, the sentence says "in one of two runs".
