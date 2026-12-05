# CLAUDE.md: Finland Mobility Intelligence

## Purpose
Learning + portfolio project. Daily pipeline on Databricks Free Edition:
Digitraffic railway API -> Bronze -> Silver -> Quality -> Gold -> Dashboard.
Goal: land a Data / AI Engineer role in Finland.

## How to help me
- I learn by doing. Explain first, then let ME write the code.
- One small step at a time. Keep answers short and simple.
- Show expected output so I can predict before running.
- Explain WHY. Correct my misunderstandings directly.
- Do not add new tools, files or steps I did not ask for.
- Never mark a step done without real output from me.

## Current status
- Current step: Step 1 (fetch + explore API data on laptop)
- Roadmap: docs/roadmap.md
- Architecture: docs/architecture.md
- Decisions: docs/decisions.md

## Conventions
- Catalog.schema: workspace.fmi
- Raw files: /Volumes/workspace/fmi/raw/trains/date=YYYY-MM-DD/trains.jsonl
- Store timestamps in UTC; show Europe/Helsinki only for display
- PySpark: from pyspark.sql import functions as F
- Notebooks take widget run_date (empty = yesterday)
- Writes must be idempotent (replaceWhere / MERGE)

## Where code lives
- Laptop: scripts/, src/, tests/, docs/, .github/
- Databricks: notebooks/ only

## Git rules
- I make all commits myself. Never run git commit or git push.
- Never add Co-Authored-By or "Generated with" lines.
- Branch per step, PR to main.

## Never
- Put tokens, passwords or workspace URLs in any file
- Commit data/ or .env
