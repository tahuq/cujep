# cujep design notes

These design notes explain why cujep keeps its price range report sorted, small and free of runtime dependencies.

Goal: price range for monetary amounts. Non-goals: anything beyond that.

- Results sorted before printing.
- Works offline; nothing to install.
- Floating-point arithmetic cannot represent most decimal cents exactly, so this case is handled explicitly.
