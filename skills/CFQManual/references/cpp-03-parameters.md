# Parameter Router: Choose the Smallest Detailed Reference

| Question | Load |
|---|---|
| Phase switches, INI/CLI paths, astrocat/extcat parsing, initializer datasets | `cpp-03a-runtime-parameters.md` |
| `process_main` runtime lensing fields or fixed numerical constants | `cpp-03b-main-parameters.md` |
| Rearrangement schema/partitioning or FD statistics/cuts | `cpp-03c-rearr-fd-parameters.md` |
| Desired outcome but no parameter name | `cpp-03d-tuning-guide.md` plus one file above |

## Mutability rule

Runtime precedence is `compiled defaults < INI < CLI`, but CLI is not an
interface to every RuntimeConfig field. Confirm all three questions:

1. Does the selected variant expose the field in `RuntimeConfig`?
2. Is it settable through INI, CLI, or both?
3. Does Lite retain the underlying branch?

Values absent from RuntimeConfig require a source/header edit and rebuild.
`cpp_Lite/Initialize.hpp` owns its ordinary compiled defaults; Standard
normally owns them in `config/*.hpp` and `config/pathconfig.hpp`.
