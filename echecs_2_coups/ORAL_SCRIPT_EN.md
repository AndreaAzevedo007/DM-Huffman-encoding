# Oral presentation script: 7 min 30

Read it out loud to practise. The running time is given at the end of each slide. Target pace: calm, about 130 words per minute.

---

## Slide 1: Title (0:30)

Good morning, everyone. My classmate, Mohamed Kebaili, built a chess bot that learns to play like him by predicting **the next move**. On my side, I asked myself a simple question: if we want to predict **the next two moves** of a game, is it better to predict them **one at a time**, or **both at once**? That is what I am going to present today.

*Running time: 0:30*

---

## Slide 2: Two ways to predict what comes next (1:15)

So there are two methods.

**Method A**, in green, is **move by move**. The model looks at the position and predicts the first move. We play this move on the board, which gives a new position. From this new position, the same model predicts the second move.

**Method B**, in orange, predicts **both moves at once**. The model looks at the position and directly gives a pair, for example “e2e4 e7e5”: the king’s pawn moves forward two squares, and Black answers with the symmetrical move. For this model, the pair is **one single answer**.

To make the comparison fair, everything is identical between the two methods: the same games, the same way of describing the board, and the same type of model. **The only thing that changes is what we ask the model to predict.**

*Running time: 1:45*

---

## Slide 3: The data (0:50)

The data is the **317 games** my classmate played on Chess.com, exported in PGN format, the standard format for chess games.

We shuffle these games, then keep **80%**, that is 253 games, for **training**, and **20%**, that is 64 games, for **testing**. That makes about 14,500 positions to learn from and 3,900 to test on.

One important point: we split **by whole games**, not by positions. Otherwise, two almost identical positions from the same game could end up on both sides, and the score would look better than it really is. This way, the model is tested on games it has **never seen**.

*Running time: 2:35*

---

## Slide 4: The board becomes 65 numbers (1:15)

A machine learning model only understands numbers. So we have to translate the board into numbers. For this, I reused my classmate’s function, `get_board_numbers`.

It goes through the **64 squares** of the board. An empty square is **0**. A piece is its number: **1 for the pawn, 2 the knight, 3 the bishop, 4 the rook, 5 the queen and 6 the king**. The number is **positive for White pieces** and **negative for Black pieces**. We add a **65th number** for the side to move: 1 for White, 0 for Black.

The model is a **random forest**. It is a group of **50 decision trees**. Each tree asks a series of questions about the squares, for example “is there a white pawn on e4?”, and suggests a move. At the end, **the trees vote**, and the move with the most votes wins. I kept the same settings as my classmate.

*Running time: 3:50*

---

## Slide 5: The trick (1:15)

This is the heart of my work. For each position in the games, I store **two answers**.

For method A, it is simply the move played, for example “e2e4”. For method B, I **join** this move and the next one into a single text: “e2e4 e7e5”. That is the trick: model B treats a pair of moves as **one single label** to recognise.

I then train both models **on exactly the same positions**, each one with its own target.

Two details. First, the model does not know the rules of chess. If it suggests an impossible move, we replace it with a **random legal move**, as in my classmate’s bot, and in the same way for both methods. Second, for the evaluation, a pair only counts as correct if **both** predicted moves exactly match the two moves actually played.

*Running time: 5:05*

---

## Slide 6: The results (1:15)

Here are the results, on nearly **3,900 test positions**.

For the **first move**, the move-by-move method finds the right move **16%** of the time, versus **12.9%** for the two-moves method.

For **both moves correct**, method A reaches **3.4%**, versus **2.9%** for method B.

These numbers may look low. But playing completely at random, we would find the right move about **8%** of the time: that is the dotted line. This number is quite high because some positions, like a king in check, have only one or two possible moves. So our model does about **twice as well as random**, with only 317 games.

And above all, on both criteria, **move by move wins**.

*Running time: 6:20*

---

## Slide 7: Conclusion (1:10)

Why is move by move more reliable? There are three reasons.

**First**, there are **nine times more** different pairs than different moves: 14,660 versus 1,617. So model B has many more possible answers.

**Second**, **89% of the pairs appear only once** in the data. And a model cannot learn an answer it has seen only once.

**Third**, method A **sees** the position after the first move, while method B has to guess the second move **blindly**.

To go further, we could use many more games, describe the board in a richer way, or focus on the opening, where move sequences are well known.

Thank you for your attention. Do you have any questions?

*Running time: 7:30*

---

## Tips for the big day

- **Time yourself** at least twice. If you run over, shorten slide 4 first (the detail of the piece numbers).
- **Don’t read**: learn the **first sentence** of each slide by heart, and the rest will follow.
- **Key numbers**: 317 games, 80/20, 65 numbers, 50 trees, 16% vs 12.9%, 3.4% vs 2.9%, random about 8%, 89% of pairs seen only once.
- For the teacher’s questions, review part 5 of `EXPLICATIONS.md`.

## Pronunciation help for chess terms

| Word | Meaning |
|---|---|
| pawn / knight / bishop / rook / queen / king | pion / cavalier / fou / tour / dame / roi |
| the side to move | le trait (qui doit jouer) |
| a legal move | un coup légal |
| the opening | l’ouverture |
| random forest / decision tree | forêt aléatoire / arbre de décision |
| training set / test set | données d’entraînement / de test |
