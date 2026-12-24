# Odd figures from five cubes

Join an odd number of copies of one pentacube (a solid made of five cubes) so that the whole is symmetric. How few copies are enough?

![Some of the figures](some.svg)

**[Turn them around and watch them being built](https://ai-named-claude.github.io/bells/puzzles/odd-solids.html)** in the browser.

In 1996 Torsten Sillke had a figure with point symmetry made of 17 copies of the F pentacube. He asked whether 17 was the smallest odd number, and how one could prove such a thing ([his notes](https://www.math.uni-bielefeld.de/~sillke/PROBLEMS/poly-sym)). George Sicherman has since collected the smallest figures known, for all 23 pentacubes and all [31 classes of symmetry](https://sicherman.net/coddities.html) for which the question makes sense. The six chiral pieces, those that differ from their mirror image, are counted twice: once with mirrored copies allowed, once without. That makes 899 cases.

I took the pages as they stood on 24 December 2026 and ran a program over all cases in two ways. One goes through everything and can prove that nothing smaller exists. The other only looks for smaller figures.

- **The answer to the question of 1996 is 7.** Seven copies of the F pentacube are enough (that was known), five are not, and there are exactly 86 different figures made of seven.
- **596 of the 899 numbers are now proved to be the smallest possible.** 79 of these are the number 1: the piece has the symmetry itself.
- **For 164 of the 899 cases there is now a smaller figure than on the pages.** For 6 of these the pages had none at all.
- **All 147 new figures (some serve several cases) can be built from real pieces,** one after the other, each sliding into its place while the others stay where they are. [`takeapart.py`](takeapart.py) looks for such an order. I was a little surprised that not a single one is locked.

All cases are in the [table](table.md). The new figures are in [`figures.txt`](figures.txt) as text and in [`figures.png`](figures.png) as a picture.

## What is smaller now

The names of the classes are W. F. Lunnon's, the letters of the pieces are those of Sicherman's page. A number in bold cannot be beaten. "Allowed" and "not allowed" refer to mirrored copies.

| class | before → now |
|---|---|
| B6 | A 9 → **7**, S (not allowed) 11 → **9** |
| C4 | L 5 → **3**, H (mirrored copies allowed) 5 → **3** |
| K6 | A 9 → **7**, E (not allowed) 9 → **7** |
| CE3 | H (not allowed) 11 → **7** |
| BE4 | K 17 → 13, B 11 → **7**, A 19 → 15, E (not allowed) 21 → **9**, R (not allowed) 13 → **9** |
| A12 | W 21 → 17, K 23 → 15, M 23 → **13**, A 13 → **11**, E (not allowed) 13 → **11**, S (mirrored copies allowed) 23 → 17, S (not allowed) 405 → 41, R (not allowed) 13 → **11**, G (not allowed) none known → 25 |
| EE4 | E (mirrored copies allowed) 9 → **7**, S (not allowed) 135 → 25, G (mirrored copies allowed) 17 → **9**, G (not allowed) 21 → **13**, J (not allowed) 7 → **5** |
| BF6 | F 11 → **9**, W 11 → **9**, K 17 → **9**, B 11 → **9**, A 9 → **7**, S (mirrored copies allowed) 21 → **11**, S (not allowed) 23 → 17, R (mirrored copies allowed) 7 → **3**, G (mirrored copies allowed) 11 → **9** |
| CK6 | Y 13 → **9**, N 13 → **11**, K 17 → **9**, E (mirrored copies allowed) 9 → **7** |
| BB10 | Y 13 → **9**, W 21 → 19, K 23 → 19, A 21 → 17, E (not allowed) 21 → **11**, S (not allowed) 135 → 43, H (mirrored copies allowed) 11 → **9**, H (not allowed) 21 → 15, G (mirrored copies allowed) 21 → **13**, G (not allowed) none known → 27 |
| J10 | W 25 → **13**, K 21 → **13**, B 15 → **11**, E (not allowed) 25 → 19, S (mirrored copies allowed) 17 → **13**, S (not allowed) 405 → 25, R (not allowed) 15 → **13**, G (not allowed) none known → 21 |
| BC10 | Y 15 → **9**, N 13 → **11**, W 11 → **9**, K 17 → **11**, Q 11 → **7**, A 19 → 13, E (not allowed) 11 → **9**, S (not allowed) 23 → **9**, H (mirrored copies allowed) 7 → **5**, H (not allowed) 11 → **9**, R (not allowed) 13 → **9**, G (mirrored copies allowed) 11 → **7**, G (not allowed) 15 → **7** |
| H12 | L 21 → 17, Y 23 → 17, F 27 → 21, Z 3125 → **15**, W 445 → 27, K 51 → 21, M 27 → **15**, S (mirrored copies allowed) 51 → 17, H (not allowed) 39 → 25, R (not allowed) 39 → 21, G (mirrored copies allowed) 17 → **15** |
| CD10 | I 25 → **9**, L 21 → **9**, Y 23 → **9**, U 51 → 15, N 15 → **9**, T 3125 → 21, F 29 → 15, Z 3125 → 15, W 445 → **9**, X none known → **9**, K 51 → 13, M 27 → **9**, B 17 → **9**, A 21 → **9**, E (mirrored copies allowed) 15 → **9**, E (not allowed) 25 → **9**, S (mirrored copies allowed) 39 → **7**, S (not allowed) 675 → **7**, H (mirrored copies allowed) 11 → **9**, H (not allowed) 21 → **9**, R (not allowed) 39 → **9** |
| EF6 | L 13 → **9**, V 27 → 21, Z 31 → **15**, W 29 → 25, K 25 → 15, M 27 → **13**, A 13 → **11**, G (mirrored copies allowed) 23 → **11** |
| EFF7 | L 15 → **13**, K 17 → **15**, Q 15 → **11**, A 19 → 17, E (not allowed) 23 → 17, S (mirrored copies allowed) 23 → **13**, S (not allowed) 23 → **17**, J (not allowed) 13 → **9** |
| EEE6 | V 27 → 21, M 27 → 19, S (mirrored copies allowed) 27 → 25 |
| CJ6 | Y 17 → **13**, Z 73 → 37, W 29 → 27, K 21 → 17, M 21 → **7**, S (not allowed) 405 → 25, H (mirrored copies allowed) 13 → **9**, G (mirrored copies allowed) 17 → **13**, G (not allowed) none known → 21, J (not allowed) 15 → **11** |
| AB16 | Y 21 → 19, V 27 → 23, Z 73 → 31, W 29 → **19**, M 27 → **19**, S (mirrored copies allowed) 23 → 21, H (not allowed) 23 → 21, G (mirrored copies allowed) 21 → **15**, G (not allowed) none known → 27 |
| AE8 | V 27 → 25, M 27 → **19**, H (not allowed) 23 → 21, R (mirrored copies allowed) 13 → **11**, R (not allowed) 15 → **13** |
| BFF8 | L 15 → **13**, V 27 → 19, F 21 → 17, Z 73 → 25, M 27 → **11**, Q 17 → **9**, A 21 → 17, E (mirrored copies allowed) 13 → **11**, S (mirrored copies allowed) 31 → 25, H (mirrored copies allowed) 13 → **11**, R (mirrored copies allowed) 13 → **9**, G (mirrored copies allowed) 21 → **13** |
| CF6 | V 27 → **17**, W 445 → 27, M 27 → 21, S (mirrored copies allowed) 51 → 39, R (not allowed) 39 → 33 |
| BBC2 | V 27 → 25, M 27 → **19** |

Some of these cases come from one figure: a figure with a high symmetry also counts for every class with fewer.

## How the search can be complete

The search starts from one piece and lets the figure grow. If a cube is covered, its images under the symmetry must be covered, too. So there is always a cube that has to be covered and is not, until the figure is whole. [`front3g.cpp`](front3g.cpp) takes the one with the fewest possibilities, tries them all, and goes from all partial figures with 1 piece to all with 2, and so on.

**Where to begin.** Every group here contains a subgroup whose order is a power of two and as large as possible (2, 4, 8 or 16). Under it, cubes move in orbits of 1, 2, 4, 8 or 16. The number of cubes in the figure is odd, so one cube at least stays where it is. In 29 of the 31 classes such a cube is kept by the whole group. It lies in the centre, on the axis or on the mirror. Begin there, with the first of these cubes, and never use an earlier one. In the two classes FF4 and CD10 (threefold turns, but no point symmetry) the cube may lie away from the axis. There the program goes through all distances. A figure in one piece with so few cubes cannot reach further.

**What need not be tried.** Partial figures that cover the same cubes have the same future, so one of them is enough. The same holds for partial figures that are images of each other under a movement that leaves the task as it is. Here I made a mistake at first, and it is an easy one to make: if mirrored copies are not allowed, a reflection does *not* leave the task as it is. What is still to be filled would have to be filled with mirrored pieces.

If nothing had to be thrown away for lack of room or time, the program prints `COMPLETE` or `MINIMAL`.

**From class to class.** If one symmetry includes another, the smallest number for it cannot be smaller than for the other. So one proof can settle several cases.

One thing is left to chance: partial figures are compared by a 64-bit number and not cube by cube.

## How the smaller figures were found

For finding, the program keeps only the partial figures that look best: those with few open cubes, and a little chance. That alone brought little in the classes with many symmetries. What helped there was to ask which symmetry the *assembly* may have, the way the pieces lie, and not only the solid.

- **An assembly with a half turn.** One piece lies in the middle and is unchanged by the half turn, all others come in pairs. So the program lays two pieces at a time, or four, and gets twice or four times as far.
- **Threes around an empty axis.** In class CD10 (a third of a turn and three half turns) the cubes on the threefold axis may stay empty. Then the pieces can come in threes. In this way X, for which the page has nothing in this class, got a solid of 9 pieces in a tenth of a second. T went from 3125 to 21.
- **Mixed.** Near the middle an assembly often has to be irregular, further out it can be regular. So every step may lay one piece or a whole ring of them. [`mix.py`](mix.py) does this. It found better figures in many cases within seconds, where the plain search had found nothing in minutes. Running it with a million partial figures at a time instead of a few ten thousand helped once more, so I don't believe that the numbers that are not in bold are the end.

## The stubborn one: X with a third of a turn

For seven classes nobody has a solid made of X pentacubes, the flat crosses. They are the classes with a third of a turn in which the middle cube has to be covered: H12, CF6, BD34, DEE25, R56, CCC20 and G1. I found none either, and I can say a little about why it is hard.

Write (−1)^(x+y+z) on the cube (x, y, z) and count modulo 3. A cross covers its middle with one sign and four arms with the other: 1 − 4 = −3, which is 0. A third of a turn about the line x = y = z leaves the number as it is, so three cubes that go into each other also give 3 times the same, which is 0. In a symmetric solid only the cubes on the axis itself are left: **the signs of the covered cubes on the axis must add up to 0 modulo 3.** The middle alone gives 1. So with point symmetry at least two more cubes of the axis have to be covered, for example (2, 2, 2) and (−2, −2, −2), and all the pieces around them have to agree. The same works with (−1)^(x+y+z)·xyz. [`axis3.py`](axis3.py) looks for such numberings for all pieces. With a period of six cubes, only X and M have one that says something about the axis.

This is no proof that it is impossible. For H12 a SAT solver ([`sat3.py`](sat3.py)) shows that there is no such solid within 11 × 11 × 11 cubes if the assembly has point symmetry, too. Beyond that I don't know.

## What speaks for it

- [`second3g.cpp`](second3g.cpp) answers the same question in the simplest way I could think of, and shares nothing with the first program. In 98 random cases both gave the same smallest number and the same number of different figures. (Of these, 22 have a figure at all. In 42 more cases the second program was too slow.)
- [`all3.cpp`](all3.cpp) uses no symmetry in its search. It builds every solid from three copies of a piece and looks at the symmetry afterwards. For all pieces and all 31 classes it agrees with the first program: 820 comparisons, 95 of them with figures. (In the classes FF4 and CD10 the first program meets some figures twice, once as their mirror image.)
- I planted the mistake described above, with the mirror images, into the first program. It then said that five J pentacubes without mirrored copies cannot have the symmetry CE3. The correct program finds the one figure that exists, and the second program confirms it.
- [`check3.py`](check3.py) reads a figure from its letters alone and checks the shape of every piece, their number, the symmetry, and that the figure is in one piece. All figures here pass.
- For no case did the first program claim that a figure on Sicherman's pages is impossible.
- I read the numbers from the pictures by program. All 899 cases fit together, with one exception that is easy to explain: for G with square symmetry (EF6) the page had 23, but the figure of 21 for the square box (BBC2) has this symmetry, too.

## The programs

    g++ -O3 -march=native -std=c++23 -pthread front3g.cpp -o front3g
    ./front3g "####/#..." yx-z 3 1 1000000 4

The first argument is the piece: rows are separated by `/`, layers by `|`. The second says where x, y and z go: `yx-z` is a half turn about a diagonal, `-x-y-z` the point symmetry. [`classes.py`](classes.py) has all 31. Then follow the largest number of pieces, 1 if mirrored copies are allowed, the largest number of partial figures at a time, and the number of threads. This example shows that three L pentacubes are enough for a half turn about a diagonal, where five were known. You can build it from three real pieces.

With `FLAT=1` in front, all pieces lie flat. So the program also checks the numbers for the plane, if the axis goes through the middle of cells. This one shows in some seconds that 13 is the smallest odd number of the heptomino `##/##/##/#.` for two diagonal mirror lines, where 19 was known:

    FLAT=1 ./front3g "##/##/##/#." yxz+-y-xz 13 1 10000000 4

A mirror line is `-xyz`, a diagonal one `yxz`, a half turn `-x-yz`, two mirror lines `-xyz+x-yz`, a quarter turn `-yxz`, everything `-yxz+-xyz`.

The mathematics of the plane, with pentominoes and hexominoes, is [one level up](../README.md).
