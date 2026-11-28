# Release plan

1. Measure which span restrictions exclude gold roles. Compare a wider-window candidate to the current ranker on development and retain an unchanged reference for any release comparison.
2. Version the source, data manifests, and model weights. Document local commands and run checks that require no credentials. Confirm an offline sample can run from the published weights.
3. Measure exact-span and role scores using both known and detected triggers. Publish precision, recall, and the results on provisional real and fictional data separately. Preserve the better option when there is a tradeoff.
4. Maintain one project entry on tacitus.me and link from GitHub to the Hugging Face artifacts. Verify the rendered link and the model release. Keep independent review and broader domain evaluation in the roadmap.
