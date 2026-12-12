# ObservationVocabulary

**Specification ID:** `contracts.resources.obs-vocab`  
**Depth:** D2 logical and scientific definition.

An ObservationVocabulary identifies a set of categorical observations and their interpretation within that declared vocabulary. It establishes meaning for category references; it does not assign observations to positions, which belongs to [CategoricalObservationField](obs-field.md).

## Scientific definition

An ObservationVocabulary identifies the categorical observations and their interpretation within the declared vocabulary. Equal spelling in different vocabularies does not establish category equality, and a category reference is meaningful only relative to its vocabulary identity ([identity semantics](../core/identity.md#identity-semantics)).

## Logical information model

| Logical content                                              | Relationship check                                 |
| ------------------------------------------------------------ | -------------------------------------------------- |
| Declaration identity, category membership and interpretation | Category references resolve within this vocabulary |

**Observation category** is a vocabulary-local entity. **Category interpretation** is the declared scientific meaning of the category within that vocabulary. **Vocabulary membership** states which categories the vocabulary contains. A category reference is a vocabulary identity together with a vocabulary-local category; dictionary indices and display labels are representations, not globally meaningful identities.

A producer such as [ObsField](../../substrates/obsfield.md) requires a finite nonempty vocabulary; that production condition does not turn vocabulary size into a shared-identity claim.

## Scientific guarantees

A resource claiming this contract shall identify the categorical observations and their interpretation within the declared vocabulary. A consumer shall be able to assess the applicable clauses without private producer conventions.

Vocabulary identity, category meaning and allowed categories remain declared. Local dictionary indices are not portable global category identities. Reused integer ranges or display labels from an unrelated vocabulary are not shared-identity evidence.

## Representation and interchange

[Arrow dictionary arrays](https://arrow.apache.org/docs/python/data.html#dictionary-arrays) represent categorical values through dictionaries and indices; reordering dictionaries without changing scientific categories preserves the categories, while a changed category meaning is not dictionary recoding ([identity preservation](../core/identity.md#identity-assignment-and-preservation)). Interchange must retain the vocabulary declaration and its interpretation. Concrete category encodings and checks remain detailed-design work (Q1).

## Conformance assessment

| Case                                               | Expected disposition                                               |
| -------------------------------------------------- | ------------------------------------------------------------------ |
| Category reference outside the declared vocabulary | Reject within the checked scope.                                   |
| Dictionary reordering with unchanged categories    | Preserve scientific categories.                                    |
| Equal labels from different vocabularies           | Do not treat as equal categories.                                  |
| Changed category meaning                           | Not a recoding; a changed declaration requires the evolution rule. |

Assessment inspects declared meaning and guarantees; concrete vocabulary profiles and executable checks remain detailed-design work.
