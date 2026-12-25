# The tables

| file | what | made from | license of this table |
|---|---|---|---|
| `elements.csv` | 118 chemical elements: name, atomic number, symbol | [Bowserinator/Periodic-Table-JSON](https://github.com/Bowserinator/Periodic-Table-JSON) | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| `countries.csv` | 193 independent countries with one capital: name, capital, calling code, internet domain | [mledoze/countries](https://github.com/mledoze/countries) | [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/) |
| `school.json` | 2,165 math word problems: question, final number, number of calculations in the official solution | [GSM8K](https://github.com/openai/grade-school-math) | MIT, see [`NOTICE`](../NOTICE) |

We only picked columns and rows: elements 1 to 118 in small letters; countries that are marked as independent and have exactly one capital. A calling code is left empty if the country has several. Values that occur twice, such as `+1`, are left out by the program, because then the back of the card has no single answer.

The two tables grade the answers. No lesson is made from them, except in the comparison arm `key`.

The school problems are 665 of the test set (we keep the other half closed for a later exam) and 1,500 of the practice set. None of our lessons is made from them.
