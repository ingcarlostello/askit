# Eval

Evaluation question set and scripts (plan, Phase 7). They call the API like a client and never import from `apps/`.

## Fictional businesses

Each folder under `businesses/` holds one fictional business's documents, synthetic and in Spanish. The public demo uses the same files, so the evaluation measures what visitors get.

- `la-terraza/documents/`: the demo restaurant. Its menu (`carta.csv`), FAQ (`preguntas-frecuentes.md`), policies (`politicas.docx`) and opening hours and location (`horarios-y-ubicacion.txt`): 43 passages.
- `logistica-express/documents/`: a second business, loaded only in development, so the questions that try to mix businesses have another business to cross into: 5 passages.

To load them, sign in as each business's owner and upload the files from Documents. In development, La Terraza belongs to a second Clerk account (`la-terraza+clerk_test@example.com`, which signs in with the code `424242`), and Logística Express sits in the owner's own business.

Some questions must stay without an answer: nothing in La Terraza's documents mentions parking, bitcoin or deliveries. Keep it that way when editing them, or the evaluation's "not in the documents" questions stop meaning anything.
