---
name: rdb2rdf-transformation-rules
description: >-
  Domain reference library for RDB2RDF views, formal entity-preservation
  specifications, and transformation rule patterns (CTR, DTR, OTR). Activate
  whenever a task requires formal definitions, theoretical assumptions, or
  pattern specifications grounded in the Stage 1 reference documents.
metadata:
  stage: "stage-1"
  version: "1.0"
---

# RDB2RDF Transformation Rules — Reference Guide

This skill provides access to the formal reference literature for RDB2RDF
views and transformation rule generation. Follow the active task's own
instructions for inputs, constraints, and output format; use this skill
strictly to locate and consult the authoritative domain definitions below.

## Reference Routing (`references/`)

Load only the reference file(s) relevant to the current analytical need:

| Reference File | Length | Consult When You Need |
| :--- | :--- | :--- |
| `references/rdb2rdf-views.pdf` | 5 pages | Conceptual framework of RDB2RDF views, relational view definitions, and core terminology. |
| `references/formal-especification-of-entity-preserving.pdf` | 2 pages | Formal assumptions, definitions, and criteria to determine entity-preserving compliance. |
| `references/transformation-rules-patterns-rdb2rdf-views.pdf` | 2 pages | Formal definitions and structures of Transformation Rule patterns (`CTR`, `DTR`, `OTR`) and structural relational paths. |

## Usage Guidelines

- Always ground formal terminology, criteria, and classifications in the
  corresponding document under `references/` rather than relying on memory.
- Load only the documents needed for the active step to keep context concise.
- Check `scripts/` or `assets/` only if the task requires auxiliary utilities
  or static templates placed there.
