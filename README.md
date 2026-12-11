# Tensor Practice

A session-only Python exercise editor. Switch problems under Exercises, use Ctrl/Command + Enter to run, and toggle Vim for modal editing. Reloading clears all drafts and progress.

The theme follows your system until you switch Dark mode. The output panel opens on the first failed test (or the example if all pass). Choose a case to compare results and expand the inputs or print output. All tests run for each submission.

## Run locally

Use Python 3.9+ from the repository root. The setup script downloads and verifies CodeMirror 5.65.18, Pyodide 0.27.7 and NumPy 2.0.2. Skip setup if the dependencies are already bundled.

```sh
python3 setup.py
python3 -m http.server 8000 --directory dist
```

Open http://localhost:8000. You can also serve the prepared dist directory on a static host with WebAssembly support. Python runs locally in a Web Worker. Run only code you trust. The worker can make network requests.

## Exercises

Exercises 1–21 adapt [Tensor Puzzles by Sasha Rush and Marcos Treviso](https://github.com/srush/tensor-puzzles) to NumPy. Aim for a single line under 80 columns using broadcasting, indexing, arithmetic, comparison, matrix multiplication and earlier helpers. The checker evaluates shapes and values, leaving style to you. The sum exercise accepts both scalar and single-element results.

Exercises 22–26 cover cosine similarity, item-based collaborative filtering, a simultaneous matrix factorization update, two-tower retrieval and manual differentiation. Use full NumPy for these.

## Development

Edit generate.py and run it with NumPy 2 installed to regenerate dist/puzzles.json. Run node test.cjs with Node 22 after setup to check the actual WebAssembly runtime, exercise fixtures, incorrect shapes and exceptions. The tests contain example solutions.
