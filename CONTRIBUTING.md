# Helping with bloodmap

The most useful help is a **small piece of code that bloodmap gets wrong**. [Report it here](https://github.com/nerview/bloodmap/issues/new/choose).

## Change the code

1. Install [Blood](https://github.com/anomalyco/blood) 0.0.28 and what its
   [Windows guide](https://github.com/anomalyco/blood/blob/dev/docs/windows-bootstrap.md) lists.
2. Make your change in `src/`. The [README](README.md#build-it-yourself) says what each file does.
3. Add a test next to the others in `src/graph_tests.blood`, `src/ask-tests.blood` or `src/systems-tests.blood`.
4. Run the tests and build:

   ```powershell
   blood test
   blood build bloodmap.main --release -o bloodmap.exe
   ```

If you change how calls are found, please also run the [comparison](bench/README.md) on a project or two and put the
numbers in your pull request, including any that got worse.

Please don't copy code from Graphify or other tools into bloodmap.
