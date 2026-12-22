# Integrations panel contract

The panel is a direct child of Drawing Review Lab. [bundle.yaml](bundle.yaml)
orders the four named command folders. [README.md](README.md) owns the user
index and [AGENTS.md](AGENTS.md) owns maintenance guidance. This container
has no entry-point script.

The pyRevit 7.0 profile recognizes the content, invoke, and link suffixes.
The parser skips the unknown checkbox suffix and the corresponding layout
entry has no matching child. The pyRevit 7.2.0+ profile also includes
[Show Training Details](Show%20Training%20Details.checkbox/SPEC.md).

[Command source and build instructions](_Fixtures/TrainingCommands/README.md)
sit under the underscore-prefixed `_Fixtures` folder outside ribbon discovery.
The family recipe is in the content bundle's README. The family and staged
assembly are prerequisites for execution. The link also depends on a
loaded add-in. Record static, local build, and disposable-host evidence
at their respective scopes.
