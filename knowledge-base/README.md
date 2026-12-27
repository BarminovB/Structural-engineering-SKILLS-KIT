# Engineering Knowledge Base

## Purpose

The Knowledge Base stores traceable engineering information used by skills and applications. It is not an unrestricted source of calculation truth. Only reviewed and verified items may be promoted into calculation workflows.

## Knowledge types

1. **Text:** standards extracts where legally permitted, explanatory notes, methodologies.
2. **Structured data:** Nationally Determined Parameters, tables, coefficients, material properties.
3. **Visual:** figures, diagrams, nomograms, charts, and digitized data with uncertainty.
4. **Executable:** verified algorithms, reference implementations, and benchmark data.

## Source discovery and rights

Use the source registry under `knowledge-base/sources/` to record authoritative and explanatory reference families. SteelConstruction.info and its linked SCI, BCSA, Steel for Life, NSC, Steelbiz and external resources are included as discovery sources. Each linked publication or dataset must be catalogued and rights-checked individually; a link from a site does not automatically grant redistribution rights.

For every source item, record its exact title, author/organisation, canonical URL, publication date/revision, standard edition and National Annex basis, source class, copyright owner, licence/permission, access date, and allowed uses. Prefer links, independently authored notes and calculations. Do not mirror or adapt material unless the exact source's rights permit it.

See `LICENSING_AND_DATA_POLICY.md` for third-party content and external-model data-transfer rules.

## Required metadata

Every item should have a unique ID and, where applicable:

- Title and discipline.
- Standard, edition, amendment, and National Annex/country.
- Clause, table, figure, page, or other locator.
- Source class and source identifier.
- Units and sign convention.
- Extraction method and extraction date.
- Verification status, method, and evidence reference.
- Version, limitations, and intended scope.

See `metadata/knowledge_item.schema.json` for the initial machine-readable schema.

## Visual data

Store a source figure or drawing only where the rights for that exact item permit it; the default is to link to the source and not to store the file. Where a curve is digitized, record calibration points, axis types and units, extracted data, method, and uncertainty. Digitized data must not silently replace an official formula or table.

## Retrieval

Local search and structured queries are primary. Retrieval similarity does not verify the content, and the calculation engine must consume only explicitly approved data records. A local RAG/vector index is a deferred option, not a current component.
