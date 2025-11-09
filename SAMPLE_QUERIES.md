# Sample Queries for Testing the Frontend

Use these queries to test the multimodal search functionality. Try them one at a time in the search box on the web interface.

## General Objects
- `dog`
- `cat`
- `bird`
- `car`
- `tree`
- `house`
- `person`
- `flower`

## Scenes and Environments
- `beach`
- `mountain`
- `forest`
- `city street`
- `park`
- `sunset`
- `snow`
- `rain`

## Activities and Actions
- `running`
- `jumping`
- `playing`
- `sleeping`
- `eating`
- `swimming`
- `dancing`
- `reading`

## Combinations (More Specific)
- `person with dog`
- `cat on couch`
- `dog playing fetch`
- `person running in park`
- `sunset over ocean`
- `snow covered mountain`
- `city at night`
- `family at beach`

## Colors and Styles
- `red car`
- `blue sky`
- `green grass`
- `white snow`
- `black cat`
- `colorful flowers`
- `bright sunny day`
- `dark night`

## Testing Tips
1. Start with simple, single-word queries like "dog" or "cat"
2. Progress to more specific queries like "person with dog"
3. Try color-based queries like "red car"
4. Compare results between Nova and Cohere models in the split-screen view
5. Note which model returns more relevant results for different query types

## Expected Behavior
- Results should appear in both the Nova (left) and Cohere (right) panels
- Each result shows a thumbnail image and similarity score
- Results are ranked by similarity score (highest first)
- The interface should be responsive and load results within a few seconds
