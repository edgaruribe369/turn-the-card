# turn-the-card

> **Status, December 25, 2026: working draft, not peer reviewed.** One model, one seed per arm. Every pass mark was fixed before the answers it speaks about existed, and the ones we missed are listed, too. Other models and a second seed are next.

**A small language model knows that Poland's calling code is +48. Ask it which country has +48, and it says Egypt.** Most of what such a model knows can only be read from one side, like a card that nobody ever turned over.

This project lets the model repair that by itself. Ask it for everything it knows, keep the answers it's sure of, turn them over with a few lines of program, and let it practice them from the other side. Nobody tells it a single right answer. It takes ten minutes on a laptop.

Right answers from the back, in wordings that no lesson had (Qwen3-0.6B-Base, atomic numbers and calling codes):

| | before | practiced the same facts from the front | **practiced them turned over** |
|---|---:|---:|---:|
| the half whose cards were turned (292 questions) | 11% | 14% | **70%** |
| the other half (318 questions) | 9% | 10% | 8% |
| turned cards that were out of reach before: the right name in none of nine answers (72 cards) | 1% | 1% | **94%** |

How far it would get was written down before the first lesson: 68% for the 70%.

With cards copied from a public table instead of the model's own it's 97%. We had bet that the table would be at most ten points better, and lost. The table has a card for all 146 elements and countries of that half, the model was sure of only 107. Where it had its own card, its own is nearly as good (95% against 98%).

The paper is in [`paper/turn-the-card.pdf`](paper/turn-the-card.pdf).

## The price: it stops in the middle

After the practice the model knows that element 97 is berkelium, and that berkelium is written Bk. Ask it for the *symbol* of element 97, and it says "berkelium" and is done. For 83% of the elements it now knows both steps, and it gets 0% of these questions right. Before the practice it knew both steps for few elements, and then it usually took both.

It also does this with elements whose card was never turned. There it names an element, too, only the wrong one:

| Asked for the symbol of an element, given its number: the answer is ... | a symbol | the name of an element | the right name |
|---|---:|---:|---:|
| turned half, before | 72% | 22% | 7% |
| turned half, after | 0% | 100% | 89% |
| other half, before | 66% | 16% | 0% |
| other half, after | 0% | 94% | 12% |

**The knowledge stays on the card, the habit takes the whole door.** What the model learned about element 97 went to element 97 and nowhere else. What it learned about *questions* went to all of them: if there's an atomic number in the question, say a name.

## Can it learn to go on?

We gave it 108 more lessons that walk the whole way, such as "Atomic number 70 is ytterbium, and the symbol of ytterbium is Yb". A program makes them from the model's own cards, about 18 elements only. Then we asked about everything else.

| Right answers | before | cards turned | **cards turned, and walks with 18 elements** |
|---|---:|---:|---:|
| symbol of an element, given its number: cards turned, never walked (31 questions) | 26% | 0% | **77%** |
| capital of a country, given its calling code: never walked (86 questions) | 9% | 13% | 7% |
| the same, with three solved questions about giraffes, bees and Paris in front that say the middle aloud | 6% | 14% | **58%** |

So finishing is learned once and works for other elements. For another kind of question it has to be called: the practice alone doesn't do it, the three examples alone don't do it, together they do. Of the 46 countries for which the model knows both single steps, it then walks all 46.

We had bet that no practice would be needed, because the knowledge is there and a good question would bring it out. That was wrong. Even if we write the first words for the model with the turned cards ("The element with the atomic number 97 is"), it adds "berkelium" and stops. And one direction stays worse than before: from the symbol to the number it was right in 76% of the cases before any practice, 17% after the cards, 46% after the walks.

## Facts have to be turned one by one. What about a way?

Knowing two atomic numbers is one thing, saying which is higher is another: that isn't a fact, it's a way of working something out. So [`which_is_higher.py`](which_is_higher.py) lets the model practice it on half of the elements, and then asks about elements and calling codes that no lesson compared.

| Right answers after 300 steps | before | answers with the name only | both numbers first | numbers, and compared aloud |
|---|---:|---:|---:|---:|
| elements that no lesson compared (160 pairs) | 60% | 89% | **98%** | 97% |
| the same pairs in other words | 56% | 79% | **96%** | 70% |
| calling codes, where the model is sure of both (77 pairs) | 38% | 60% | 52% | **68%** |

A guess is right in half of the cases. So a way of working something out does what a fact doesn't: practiced on some elements, it works on the others, in whatever form the answer was practiced. With countries it only half works. There the comparing itself moves along. The model says things like "Afghanistan is code 937, Malawi is code 267. 937 is more than 267. So it is Afghanistan." What fails is the number: Afghanistan has 93, and asked for that code alone, the model says 93 nine times out of nine.

## The habit goes to school

Did the practice change anything else? We gave the model a school exam: math word problems from GSM8K, one first answer each. No card has a calculation on it, and we expected no change.

| Right answers | 665 problems of the test set (seen first) | 1,500 problems of the practice set (foretold) | words per answer | fewer calculations than the official solution |
|---|---:|---:|---:|---:|
| before | 52% | 59% | 49 | 30% |
| cards turned | 48% | 56% | 41 | 37% |
| **cards turned, and 108 sentences that go one step further** | **56%** | **63%** | 53 | 25% |
| *for comparison: a copy that practiced its own solved math problems* | 55% | 63% | 51 | 26% |

Practicing one-word answers makes the model stop too early in math, too, and that costs 3 points. The 108 sentences about 18 chemical elements make it go on, and it gains 4, as much as from practicing math. So if some practice raises a school grade, part of the gain may have nothing to do with the subject. We saw this on the first 665 problems without having expected it, wrote down three marks, and then asked the other 1,500. All three were met. It's one run per arm. A second seed and an arm with equally long sentences but no second step are running.

## Use it

Asking and practicing need a Mac with an Apple chip (`pip install mlx-lm numpy`). Reading the results needs only Python.

```
python turn_the_card.py ask      Qwen/Qwen3-0.6B-Base qwen            # what does it know, and from which side?
python turn_the_card.py exam     Qwen/Qwen3-0.6B-Base qwen            # the exam before any practice
python turn_the_card.py practice Qwen/Qwen3-0.6B-Base qwen turned     # ten minutes
python turn_the_card.py practice Qwen/Qwen3-0.6B-Base qwen front      # the comparison: same facts, not turned
python turn_the_card.py look     qwen                                 # what came out

python which_is_higher.py exam     Qwen/Qwen3-0.6B-Base qwen          # the second experiment
python which_is_higher.py practice Qwen/Qwen3-0.6B-Base qwen aloud
python which_is_higher.py look     qwen

python school.py ask  Qwen/Qwen3-0.6B-Base qwen untrained              # the third: math word problems
python school.py ask  Qwen/Qwen3-0.6B-Base qwen turned runs/qwen_turned_s0_weights
python school.py look                                                  # our own answers; "look runs/qwen_school.json" reads yours
```

Our own answers are in [`answers/`](answers/). To read them with the program, copy them into a folder `runs` under the names it uses (`runs/qwen_cards.json`, `runs/qwen_before.json`, `runs/qwen_turned_s0.json`, `runs/qwen_higher_aloud_s0.json`, ...). The tests run without a model: `python -m unittest discover -s tests`.

**Your numbers will differ a little.** On a graphics chip the same model doesn't write exactly the same text twice. Before the upload we ran the third experiment again from a fresh copy of this folder: 88 of 100 problems got the same number as in our stored answers, 70 of 100 the same text word for word. The copy that also practiced walking came out +4.3 points above the untrained model, where our stored answers have +4.2.

## What we know, and how well

- **Tested with marks that were fixed beforehand** ([`exam/MARKS.md`](exam/MARKS.md)): 21 of 24 marks have a result: 13 were met and 8 missed. The other three wait for a second seed and one more arm.
- **Found afterward, by reading and sorting the answers:** that the stopping spreads to cards nobody turned, that walking works for countries if solved examples call it, and that the codes are what fails when the model compares countries.
- **One seed per arm, one model.** The main difference is far larger than chance with this many questions. Small differences between arms shouldn't be read.
- **You don't need this to look something up.** If you have the list of items, a program that asks all the fronts once and searches the answers finds 84% of the same backs without any practice. This is about the model's own memory: how much of it lies there in one direction only, and what it costs to change that.
- **The model doesn't do all of it alone.** It supplies every fact. A program holds the list of items, turns the cards and writes the questions. When we asked the model to turn its own cards, 4 of 72 cards came out usable.

## Known before

That a model trained on "A is B" doesn't know "B is A" is the *reversal curse* ([Berglund et al. 2023](https://arxiv.org/abs/2309.12288)). Training text in both directions repairs it ([Golovneva et al. 2024](https://arxiv.org/abs/2403.13799)). Letting a model write down what follows from given texts and practice it is *deductive closure training* ([Akyürek et al. 2024](https://arxiv.org/abs/2401.08574)). That a fact written into a model by training often can't be used as one step of a longer question, and that the answer then often stops at the step in the middle, is described by [Shi 2026](https://arxiv.org/abs/2611.01519). What we add: every fact comes from the model's own memory, the result is foretold from the untrained model, and the model could take these two steps at once *before* the practice. The paper names more.

## License

Programs: Apache 2.0. Texts, figures, paper and result files: CC BY 4.0. The tables and the school problems keep the licenses of their sources, see [`tables/README.md`](tables/README.md).
