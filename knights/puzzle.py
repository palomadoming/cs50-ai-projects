from logic import *

AKnight = Symbol("A is a Knight")
AKnave = Symbol("A is a Knave")

BKnight = Symbol("B is a Knight")
BKnave = Symbol("B is a Knave")

CKnight = Symbol("C is a Knight")
CKnave = Symbol("C is a Knave")

# Puzzle 0
# A says "I am both a knight and a knave."
statement = And(AKnight, AKnave)

knowledge0 = And(
    Or(AKnight, AKnave),                  # A is either a knight or a knave
    Not(And(AKnight, AKnave)),            # A cannot be both a knight and a knave
    Implication(AKnight, statement),      # If A is a knight, then the statement is true
    Implication(AKnave, Not(statement))   # If A is a knave, then the statement is false
)

# Puzzle 1
# A says "We are both knaves."
# B says nothing.
statement = And(AKnave, BKnave)

knowledge1 = And(
    #Rules of the game
    Or(AKnight, AKnave),                  # A is either a knight or a knave
    Not(And(AKnight, AKnave)),            # A cannot be both a knight and a knave
    Or(BKnight, BKnave),                  # B is either a knight or a knave
    Not(And(BKnight, BKnave)),             # B cannot be both a knight and a knave

    #Statements True or False
    Implication(AKnight, statement),      # If A is a knight, then the statement is true
    Implication(AKnave, Not(statement))   # If A is a Knave, then the statement is false

)

# Puzzle 2
# A says "We are the same kind."
# B says "We are of different kinds."

#Statements:
same_kind = Or(
    And(AKnight, BKnight),
    And(AKnave, BKnave)
)

different_kind = Or(
    And(AKnight, BKnave),
    And(AKnave, BKnight)
)

knowledge2 = And(
    #Rules of the game
    Or(AKnight, AKnave),                    # A is either a knight or a knave
    Not(And(AKnight, AKnave)),              # A cannot be both a knight and a knave
    Or(BKnight, BKnave),                    # B is either a knight or a knave
    Not(And(BKnight, BKnave)),              # B cannot be both a knight and a knave

    #Statements True or False for A
    Implication(AKnight, same_kind),        # If A is a knight, then the statement is same_kind
    Implication(AKnave, Not(same_kind)),    # If A is a knave, then the statement is not same_kind

    #Statements True or False for B
    Implication(BKnight, different_kind),   # If B is a knight, then the statement is different_kind
    Implication(BKnave, Not(different_kind)) # If B is a knave, then the statement is not different_kind         
)

# Puzzle 3
# A says either "I am a knight." or "I am a knave.", but you don't know which.
# B says "A said 'I am a knave'."
# B says "C is a knave."
# C says "A is a knight."

ASaidKnight = Symbol("A said 'I am a knight'")
ASaidKnave = Symbol("A said 'I am a knave'")

knowledge3 = And(
    #Rules of the game
    Or(AKnight, AKnave),                      # A is either a knight or a knave
    Not(And(AKnight, AKnave)),                # A cannot be both a knight and a knave
    Or(BKnight, BKnave),                      # B is either a knight or a knave
    Not(And(BKnight, BKnave)),                # B cannot be both a knight and a knave
    Or(CKnight, CKnave),                      # C is either a knight or a knave
    Not(And(CKnight, CKnave)),                # C cannot be both a knight and a knave

    #A said either "I am a knight" or "I am a knave"
    Or(ASaidKnight, ASaidKnave),
    Not(And(ASaidKnight, ASaidKnave)),

    #If A said "I am a knight"
    Implication(ASaidKnight, Implication(AKnight, AKnight)), # If A said "I am a knight" and A is a knight, then the statement is true
    Implication(ASaidKnight, Implication(AKnave, Not(AKnight))), # If A said "I am a knight" and A is a knave, then the statement is false

    #If A said "I am a knave"
    Implication(ASaidKnave, Implication(AKnight, AKnave)),         #Contradiction; A cannot be a knight and a knave.   
    Implication(ASaidKnave, Implication(AKnave, Not(AKnave))),     #Contradiction; A cannot be a knave without lying.

    #B says "A said 'I am a knave'"
    Implication(BKnight, ASaidKnave),          # If B is a knight, then the statement is true
    Implication(BKnave, Not(ASaidKnave)),      # If B is a knave, then the statement is false

    #B says "C is a knave"
    Implication(BKnight, CKnave),              # If B is a knight, then the statement is true
    Implication(BKnave, Not(CKnave)),          # If B is a knave, then the statement is false

    #C says "A is a knight"
    Implication(CKnight, AKnight),             # If C is a knight, then the statement is true
    Implication(CKnave, Not(AKnight))          # If C is a knave, then the statement is false
)


def main():
    symbols = [AKnight, AKnave, BKnight, BKnave, CKnight, CKnave]
    puzzles = [
        ("Puzzle 0", knowledge0),
        ("Puzzle 1", knowledge1),
        ("Puzzle 2", knowledge2),
        ("Puzzle 3", knowledge3)
    ]
    for puzzle, knowledge in puzzles:
        print(puzzle)
        if len(knowledge.conjuncts) == 0:
            print("    Not yet implemented.")
        else:
            for symbol in symbols:
                if model_check(knowledge, symbol):
                    print(f"    {symbol}")


if __name__ == "__main__":
    main()
