# How much does surprise cost after 1.Nf3?

A chess opening study for White, with **53 practice lines** and **36 engine evaluations across 17 positions**.

The goal is to reach a position you understand against someone who remembers more opening theory. Start with `Nf3`, `g3` and `Bg2`. Then look at Black’s center before deciding which pawn to move. The study pairs two questions at each decision point. How often did masters play this move? How much of White’s advantage did it keep?

[Main repertoire](studies/Nf3-Reti.pgn) · [Six training chapters](studies/Nf3-surprise-moves.pgn) · [Move comparisons](data/evaluations.csv)

## The first decision

`1.Nf3 d5 2.g3 Nf6 3.Bg2 e6 4.O-O Be7 5.c4 O-O 6.b3 c5`

<img src="assets/central-break.svg" width="350" alt="White to move after 6...c5. The arrow marks the two-square pawn advance from d2 to d4.">

White’s last move, `b3`, invites a second fianchetto. But the pawn on b3 does another job. It protects c4, so White can play **7.d4!?** before Black pushes past with `...d4`.

| White’s move | [Master games from this position](https://explorer.lichess.ovh/masters?play=g1f3,d7d5,g2g3,g8f6,f1g2,e7e6,e1g1,f8e7,c2c4,e8g8,b2b3,c7c5&topGames=0&moves=20) | Frequency | Stockfish, depth 30 |
| --- | ---: | ---: | ---: |
| 7.Bb2 | 1,299 / 2,526 | 51.43% | −0.23 |
| 7.cxd5 | 599 / 2,526 | 23.71% | +0.25 |
| **7.d4** | **5 / 2,526** | **0.20%** | **+0.07** |

The tradeoff was **18 centipawns** against the highest score among the three moves tested. In return, White gets a rare position with a simple rule for the exchanges.

- **Black takes on c4.** Play `7...dxc4 8.bxc4 cxd4 9.Nxd4`. The bishop on g2 now looks toward b7. The isolated c4-pawn needs watching.
- **Black takes on d4.** Take on d5 first. After `7...cxd4 8.cxd5 Qxd5 9.Nxd4`, moving the knight uncovers an attack on the queen from g2.
- **Black develops.** After `7...Nc6 8.cxd5 exd5 9.Bb2`, the second bishop helps defend d4.

## What carried over to other positions?

The most reusable move was **c3 before d4** against a kingside fianchetto. In three tested positions it appeared in less than 1% of master games and scored within 0.19 of `c4`. If Black exchanges on d4, recapturing with the c-pawn frees c3 for the knight. If the pawn stays on c3, the knight may need to develop via d2.

| Black’s setup after White plays Nf3, g3, Bg2 and O-O | Games with 5.c3 | 5.c3 | Comparison |
| --- | ---: | ---: | ---: |
| …Nf6, …g6, …Bg7, …O-O | 13 / 7,400 | +0.04 | 5.c4 +0.23 |
| …d5, …Nf6, …g6, …Bg7 | 5 / 1,895 | +0.11 | 5.c4 +0.18 |
| …f5, …Nf6, …g6, …Bg7 | 7 / 857 | +0.38 | 5.c4 +0.49 |
| …d5, …Nf6, …c5, …Nc6 | 2 / 1,997 | **−0.54** | **5.d4 +0.35** |

The last row is the warning. Black is ready for `...e5`. Spending a tempo on `c3` gives Black three pawns abreast and costs **89 centipawns** relative to `d4`. Contest the center immediately.

### Five more patterns to practice

| What to look for | White’s idea | What to check first |
| --- | --- | --- |
| Black plays …c6 and develops the c8-bishop early | Chase …Bf5 with Nh4 or …Bg4 with Ne5 | Taking on g6 can open the h-file toward your king. |
| Black plays …d6 and …e5 against c4 and Nc3 | Re1 keeps both d3 and d4 available | Calculate …e4 against the knight. In the study position, Ng5 attacks the pawn. |
| Black supports d5 with …c6 and …e6 | Develop Nc3 after c4 | If …d4 chases the knight, Na4 can pressure c5. |
| White has c4, Nc3 and d3 | Look for b4, sometimes without Rb1 | A knight on c6 attacks b4. A knight on d7 does not. |
| Black takes on c4 | Na3 threatens to recover the pawn | With …c6 and …e6 in place, a4 can prevent Black from holding the pawn with …b5. |

## How the study was built

1. **Choose positions.** Start from common replies to 1.Nf3 and group positions by the pawn structure and the placement of Black’s minor pieces.
2. **Measure rarity.** For each position, divide the number of games featuring the candidate by all games reaching that position in the [Lichess masters explorer](https://lichess.org/analysis). The [position list](data/positions.csv) contains the move orders, sample sizes and direct queries for the December 2026 snapshot.
3. **Compare the alternatives.** Screen candidates at shallow depth, then evaluate each selected move from the resulting position with [Stockfish 17.1](https://stockfishchess.org/), one thread, 64 MiB of hash and a fresh search. Use depth 30 for the central break and 23 for the other comparisons. The [results](data/evaluations.csv) give scores in centipawns from White’s perspective and the beginning of each engine continuation.
4. **Test the exceptions.** Change a pawn or knight placement and look for a reply that defeats the plan. Keep those counterexamples in the training material.

Scores in the tables use pawn units. Positive values favor White. A gap of a few centipawns can change with search depth or engine version. Each comparison is against the listed alternatives. Other legal moves may score higher.

The study leaves two questions open. Will a given opponent be surprised? Will the repertoire improve results in actual games? A move can be absent from a sample and still be known through another move order. For example, `7.Re1` appeared in zero of 2,543 games in one position and once in 1,617 in a closely related position. Both lines can return to familiar play.

## Practice and verification

Download the PGNs using **Raw** on GitHub and import them into a chess study or analysis board. Start with the [26-line Réti repertoire](studies/Nf3-Reti.pgn). Pause after `6...c5` and work out both captures before revealing the next move. The [second PGN](studies/Nf3-surprise-moves.pgn) has 27 lines in six chapters, including the positions where the usual plan fails. A line counts one complete path through the variations. Several paths share their first moves.

To check the data locally, use Python 3.11 or later. The first command below installs the one dependency into your active Python environment.

```sh
python -m pip install -r requirements.txt
python study.py
python study.py central-break
```

The script replays every PGN branch and every saved engine line, checks position queries and game-count bounds, and lists the available position IDs. It works offline after installation. To compare the saved scores with a fresh search, supply the path to a local Stockfish executable.

```sh
python study.py mirror --engine /path/to/stockfish
```

### Further study

[GM Łukasz Jarmuła’s Réti guide](https://www.chessreps.com/openings/reti-opening) covers the standard fianchetto plans. Two model games show how the central break can arise by different routes. [Kovacevic–Wagner, 2025](https://explorer.lichess.ovh/masters/pgn/rvZjVKmn) began with 1.Nf3. [Yuffa–Costa, 2023](https://explorer.lichess.ovh/masters/pgn/2Aev2wkH) reached the same position through 1.d4.
