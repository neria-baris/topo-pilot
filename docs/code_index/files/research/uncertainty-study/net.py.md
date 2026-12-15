# `research/uncertainty-study/net.py`

- Source: [research/uncertainty-study/net.py](../../../../../research/uncertainty-study/net.py)
- Kind: python
- Lines: 199

## Module docstring

> Decoder-only pre-LN transformer with named residual-stream hooks.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `torch` (lines 10, 11, 12)

### Standard library

- `__future__` (lines 4)
- `collections` (lines 7)
- `dataclasses` (lines 8)
- `math` (lines 6)
- `typing` (lines 18)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [research/uncertainty-study/core.py](core.py.md) (line 7, import)

## Top-level constants

- `HOOK_NAMES`

## Classes and functions

- **class `ErrorCode`** [L14-15]
- **class `ModelConfig`** [L23-42] decorators: @dataclass(frozen=True) - Decoder-only transformer hyper-parameters.
- **function `hook_names`** [L51-53]: `def hook_names(n_layers: int) -> tuple[str, ...]` - Hook names for a model with ``n_layers`` blocks (equals ``HOOK_NAMES`` for 4).
- **class `ModelOutput`** [L57-62] decorators: @dataclass(frozen=True) - Forward result: ``logits [B, n_ctx, vocab_out]`` and requested ``hooks`` (each
- **class `CausalSelfAttention(nn.Module)`** [L65-79] - Multi-head causal self-attention: softmax(Q K^T / sqrt(d_head) + causal mask) V.
- **method `CausalSelfAttention.__init__`** [L68-72]: `def __init__(self, cfg: ModelConfig)`
- **method `CausalSelfAttention.forward`** [L74-79]: `def forward(self, x: torch.Tensor) -> torch.Tensor`
- **class `Block(nn.Module)`** [L82-96] - Pre-LN block: ``x = x + Attn(LN(x)); x = x + MLP(LN(x))``.
- **method `Block.__init__`** [L85-92]: `def __init__(self, cfg: ModelConfig)`
- **method `Block.forward`** [L94-96]: `def forward(self, x: torch.Tensor) -> torch.Tensor`
- **class `TransformerLM(nn.Module)`** [L99-156] - Decoder-only, pre-LN, learned positional embeddings, final LN, untied unembedding.
- **method `TransformerLM.__init__`** [L114-125]: `def __init__(self, cfg: ModelConfig)`
- **method `TransformerLM._init_weights`** [L127-136]: `def _init_weights(self) -> None` - N(0, 0.02) for embeddings and matrices; residual output projections scaled by
- **method `TransformerLM.forward`** [L138-156]: `def forward(self, inputs: torch.Tensor, *, return_hooks: Sequence[str] = ()) -> ModelOutput`
- **function `_validate`** [L159-171]: `def _validate(cfg: ModelConfig) -> None`
- **function `check_causal`** [L175-199]: `def check_causal(model: TransformerLM, tol: float = 1e-06) -> None` decorators: @torch.no_grad() - Perturb one input position j of a random batch; logits at positions < j must not move.

