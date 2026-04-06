# Shop in Dutch

A game that teaches Dutch grocery-related terms and numbers.

## How to play

The game is played in terminal. It expects plain-text input (accented characters optional).

`mise run game` to play the game in normal mode.

`mise run game -- --freeplay` to play the game with no minimum level requirements. 

### Key bindings

- `ESC` or `Ctrl+C` to quit
- `Up-Arrow` and `Down-Arrow` to navigate the vocabulary list on the entry screen
- `Space` to select or unselect vocabulary list on the entry screen
- `Enter` to start the game after vocabulary list selection
- `Enter` to submit the translated answer
- `.` (dot) to move to the next level

## Gameplay

First, select the vocabulary list you want to practice.

```
  Shop in Dutch

  Select categories (space to toggle, enter to start):

    [ ] Bakery
    [ ] Cosmetics
    [ ] Dairy
    [ ] Drinks
  > [x] Fruit
    [ ] Household
    [ ] Meat & Fish
    [ ] Pantry
    [ ] Snacks
    [ ] Vegetables

  At least one category must be selected.
```

You are then presented with a shopping list and a price board.

```
 Level 1                                                                                                   0/20 translations

┌─ Shopping List ────────────────────┐    ┌─ Prices ───────────────────────────┐
│ 1. peach          [ ]              │    │ bosbes ..................... €4.00 │
│ 2. pear                            │    │ avocado .................... €1.00 │
│                                    │    │ aardbei .................... €2.00 │
│                                    │    │ druif ...................... €4.00 │
│                                    │    │ citroen .................... €5.00 │
│                                    │    │ perzik ..................... €4.00 │
│                                    │    │ appel ...................... €4.00 │
│                                    │    │ papaja ..................... €3.00 │
│                                    │    │ ananas ..................... €1.00 │
│                                    │    │ peer ....................... €1.00 │
└────────────────────────────────────┘    └────────────────────────────────────┘

                                                    Running total: €0.00


  Translate item 1: _
```

Translate each item on the shopping list.

Each correctly translated item is added to the running total price.

```
 Level 1                                                                                                   1/20 translations

┌─ Shopping List ────────────────────┐    ┌─ Prices ───────────────────────────┐
│ 1. peach          [✓]              │    │ bosbes ..................... €4.00 │
│ 2. pear           [ ]              │    │ avocado .................... €1.00 │
│                                    │    │ aardbei .................... €2.00 │
│                                    │    │ druif ...................... €4.00 │
│                                    │    │ citroen .................... €5.00 │
│                                    │    │ perzik ..................... €4.00 │
│                                    │    │ appel ...................... €4.00 │
│                                    │    │ papaja ..................... €3.00 │
│                                    │    │ ananas ..................... €1.00 │
│                                    │    │ peer ....................... €1.00 │
└────────────────────────────────────┘    └────────────────────────────────────┘

                                                    Running total: €4.00

  Correct! "peach" is "perzik"
  Translate item 2: _
```

If the item was incorrectly translated, the game provides the correct translation. The game always moves on to the next item, regardless of correctness.

```
 Level 1                                                                                                   3/20 translations

┌─ Shopping List ────────────────────┐    ┌─ Prices ───────────────────────────┐
│ 1. blueberry      [✗ → bosbes]     │    │ citroen .................... €1.00 │
│ 2. grape          [ ]              │    │ aardbei .................... €5.00 │
│                                    │    │ sinaasappel ................ €3.00 │
│                                    │    │ peer ....................... €5.00 │
│                                    │    │ pruim ...................... €1.00 │
│                                    │    │ papaja ..................... €1.00 │
│                                    │    │ mango ...................... €3.00 │
│                                    │    │ bosbes ..................... €2.00 │
│                                    │    │ druif ...................... €1.00 │
│                                    │    │ avocado .................... €4.00 │
└────────────────────────────────────┘    └────────────────────────────────────┘

                                                    Running total: €0.00

  Wrong — "blueberry" is "bosbes"
  Translate item 2: _
```

Once all shopping list items have been covered, translate the total price. The game will ask for euro and cent amounts in two separate prompts. You are only required to provide the number, not the unit.

```
 Level 1                                                                                                   4/20 translations

┌─ Shopping List ────────────────────┐    ┌─ Prices ───────────────────────────┐
│ 1. blueberry      [✗ → bosbes]     │    │ citroen .................... €1.00 │
│ 2. grape          [✓]              │    │ aardbei .................... €5.00 │
│                                    │    │ sinaasappel ................ €3.00 │
│                                    │    │ peer ....................... €5.00 │
│                                    │    │ pruim ...................... €1.00 │
│                                    │    │ papaja ..................... €1.00 │
│                                    │    │ mango ...................... €3.00 │
│                                    │    │ bosbes ..................... €2.00 │
│                                    │    │ druif ...................... €1.00 │
│                                    │    │ avocado .................... €4.00 │
└────────────────────────────────────┘    └────────────────────────────────────┘

                                                    Running total: €1.00

  Correct! "grape" is "druif"
  Total in Dutch (euros): _
```

After playing several rounds and (in normal mode) fulfilling the level-up requirements, you will get the option to increase the difficulty level.

```
 Level 1                                                                                                   20/20 translations

┌─ Shopping List ────────────────────┐    ┌─ Prices ───────────────────────────┐
│ 1. blueberry      [✗ → bosbes]     │    │ citroen .................... €1.00 │
│ 2. grape          [✓]              │    │ aardbei .................... €5.00 │
│                                    │    │ sinaasappel ................ €3.00 │
│                                    │    │ peer ....................... €5.00 │
│                                    │    │ pruim ...................... €1.00 │
│                                    │    │ papaja ..................... €1.00 │
│                                    │    │ mango ...................... €3.00 │
│                                    │    │ bosbes ..................... €2.00 │
│                                    │    │ druif ...................... €1.00 │
│                                    │    │ avocado .................... €4.00 │
└────────────────────────────────────┘    └────────────────────────────────────┘

                                                    Running total: €1.00

  Correct! "1" is "één"
  Press Enter for next round: _

  Press . to advance to level 2
```

Some of the difficulty upgrades currently include:

- removing hints (price board starts in English)
- running total can reach higher thresholds (10, 20, 50)
- running total consists of euros and cents

The list of levels and difficulty upgrades is still being worked on.