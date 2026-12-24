"""Check the PGNs and study data. Optionally rerun a comparison in Stockfish."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from subprocess import PIPE, Popen
from urllib.parse import parse_qs, urlsplit

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parent


def read_csv(filename):
    with (ROOT / "data" / filename).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def check_lines(node, board):
    """Traverse every alternative, counting each path from the root to a leaf."""
    if not node.variations:
        return 1
    count = 0
    for child in node.variations:
        if child.move not in board.legal_moves:
            raise ValueError(f"Illegal move {child.move} at {board.fen()}")
        board.push(child.move)
        count += check_lines(child, board)
        board.pop()
    return count


def check_studies():
    for filename, expected in [("Nf3-Reti.pgn", (1, 26)), ("Nf3-surprise-moves.pgn", (6, 27))]:
        chapters = paths = 0
        with (ROOT / "studies" / filename).open(encoding="utf-8") as src:
            while game := chess.pgn.read_game(src):
                if game.errors or not game.variations:
                    raise ValueError(f"Invalid PGN in {filename}: {game.errors}")
                if game.variation(0).san() != "Nf3":
                    raise ValueError(f"Expected 1.Nf3 in {filename}")
                chapters += 1
                paths += check_lines(game, game.board())
        if (chapters, paths) != expected:
            raise ValueError(f"{filename}: expected {expected}, got {(chapters, paths)}")
        print(f"{filename}: {chapters} chapter(s), {paths} legal lines")


def load_study():
    boards, totals, groups = {}, {}, defaultdict(list)
    for entry in read_csv("positions.csv"):
        key = entry["id"]
        board = chess.Board()
        for move in entry["moves"].split():
            board.push_san(move)
        query = parse_qs(urlsplit(entry["source"]).query)
        moves = ",".join(move.uci() for move in board.move_stack)
        if key in boards or board.turn != chess.WHITE or query.get("play") != [moves]:
            raise ValueError(f"Invalid position or mismatched explorer query: {key}")
        boards[key] = board
        totals[key] = int(entry["games"])

    for row in read_csv("evaluations.csv"):
        key = row["id"]
        board = boards[key].copy()
        board.push_san(row["move"])
        for move in row["line"].split():
            board.push_san(move)
        for col in ("played", "depth", "white_cp"):
            row[col] = int(row[col])
        if not 0 <= row["played"] <= totals[key]:
            raise ValueError(f"Invalid move count: {key}")
        groups[key].append(row)

    for key in boards:
        rows = groups[key]
        if len(rows) < 2 or len({r["move"] for r in rows}) != len(rows):
            raise ValueError(f"Missing or duplicate comparison: {key}")
        if len({r["depth"] for r in rows}) != 1 or sum(r["played"] for r in rows) > totals[key]:
            raise ValueError(f"Check search depths and game counts: {key}")
    return boards, totals, groups


def analyse(executable, board, depth):
    """Start each search with a fresh hash. The UCI score is relative to the side to move."""
    moves = " ".join(move.uci() for move in board.move_stack)
    with Popen([executable], stdin=PIPE, stdout=PIPE, text=True) as proc:
        try:
            print("uci", file=proc.stdin, flush=True)
            for line in proc.stdout:
                if line.strip() == "uciok":
                    break
            print("setoption name Threads value 1", file=proc.stdin)
            print("setoption name Hash value 64", file=proc.stdin)
            print("isready", file=proc.stdin, flush=True)
            for line in proc.stdout:
                if line.strip() == "readyok":
                    break
            print(f"position startpos moves {moves}", file=proc.stdin)
            print(f"go depth {depth}", file=proc.stdin, flush=True)
            score = None
            for line in proc.stdout:
                if line.startswith("bestmove"):
                    break
                fields = line.split()
                if fields[:3] == ["info", "depth", str(depth)] and "score" in fields:
                    index = fields.index("score")
                    if fields[index + 1] == "cp" and not {"lowerbound", "upperbound"}.intersection(fields):
                        score = int(fields[index + 2])
            if score is None:
                raise RuntimeError("No centipawn score at the requested depth")
            return score if board.turn == chess.WHITE else -score
        finally:
            if proc.poll() is None:
                print("quit", file=proc.stdin, flush=True)


def main():
    boards, totals, groups = load_study()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("position", nargs="?", choices=boards)
    parser.add_argument("--engine", help="Path to a local Stockfish executable")
    args = parser.parse_args()
    if args.engine and not args.position:
        parser.error("Choose a position to analyse with --engine")
    check_studies()
    print(f"{len(boards)} positions, {sum(map(len, groups.values()))} evaluated moves")
    if args.position is None:
        print("Available positions:", ", ".join(boards))
        return

    key = args.position
    board = boards[key]
    print(chess.Board().variation_san(board.move_stack))
    for row in groups[key]:
        child = board.copy()
        child.push_san(row["move"])
        count, n = row["played"], totals[key]
        depth = row["depth"]
        print(f"{row['move']:5s} {count}/{n} ({count/n:.2%}), depth {depth}, "
              f"stored {row['white_cp']:+d} cp", end="", flush=True)
        if args.engine:
            print(f", rerun {analyse(args.engine, child, depth):+d} cp", end="")
        print()


if __name__ == "__main__":
    main()
