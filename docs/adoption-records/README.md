# Adoption Records

One file per candidate that was considered for adoption, named `<registry-id>-<slug>.md`, created from [`ADOPTION-RECORD.template.md`](../../workflows/allrounder/templates/ADOPTION-RECORD.template.md).

Rules:

- A record is written at S0 and completed through S8; a rejected candidate keeps its record with the `REJECT` verdict and the failing criterion.
- `REFERENCE` records need S0–S3 only.
- `scripts/adoption_check.py` validates records that exist; new adoptions cannot ship without one.
- Retroactive records for the 40 existing registry sources are optional.

Protocol: [`docs/11-adoption-protocol.md`](../11-adoption-protocol.md).
