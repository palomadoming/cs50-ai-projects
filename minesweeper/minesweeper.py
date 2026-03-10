import itertools
import random


class Minesweeper():
    """
    Minesweeper game representation
    """

    def __init__(self, height=8, width=8, mines=8):

        # Set initial width, height, and number of mines
        self.height = height
        self.width = width
        self.mines = set()

        # Initialize an empty field with no mines
        self.board = []
        for i in range(self.height):
            row = []
            for j in range(self.width):
                row.append(False)
            self.board.append(row)

        # Add mines randomly
        while len(self.mines) != mines:
            i = random.randrange(height)
            j = random.randrange(width)
            if not self.board[i][j]:
                self.mines.add((i, j))
                self.board[i][j] = True

        # At first, player has found no mines
        self.mines_found = set()

    def print(self):
        """
        Prints a text-based representation
        of where mines are located.
        """
        for i in range(self.height):
            print("--" * self.width + "-")
            for j in range(self.width):
                if self.board[i][j]:
                    print("|X", end="")
                else:
                    print("| ", end="")
            print("|")
        print("--" * self.width + "-")

    def is_mine(self, cell):
        i, j = cell
        return self.board[i][j]

    def nearby_mines(self, cell):
        """
        Returns the number of mines that are
        within one row and column of a given cell,
        not including the cell itself.
        """

        # Keep count of nearby mines
        count = 0

        # Loop over all cells within one row and column
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):

                # Ignore the cell itself
                if (i, j) == cell:
                    continue

                # Update count if cell in bounds and is mine
                if 0 <= i < self.height and 0 <= j < self.width:
                    if self.board[i][j]:
                        count += 1

        return count

    def won(self):
        """
        Checks if all mines have been flagged.
        """
        return self.mines_found == self.mines


class Sentence():
    """
    Logical statement about a Minesweeper game
    A sentence consists of a set of board cells,
    and a count of the number of those cells which are mines.
    """

    def __init__(self, cells, count):
        self.cells = set(cells)
        self.count = count

    def __eq__(self, other):
        return self.cells == other.cells and self.count == other.count

    def __str__(self):
        return f"{self.cells} = {self.count}"

    def known_mines(self):
        """
        Returns the set of all cells in self.cells known to be mines.
        """
        if len(self.cells) == self.count and self.count != 0:
            return self.cells
        return set()

    def known_safes(self):
        """
        Returns the set of all cells in self.cells known to be safe.
        """
        if self.count == 0:
            return self.cells
        return set()

    def mark_mine(self, cell):
        """
        Updates internal knowledge representation given the fact that
        a cell is known to be a mine.
        """
        if cell in self.cells:
            self.cells.remove(cell)
            self.count -= 1

    def mark_safe(self, cell):
        """
        Updates internal knowledge representation given the fact that
        a cell is known to be safe.
        """
        if cell in self.cells:
            self.cells.remove(cell)


class MinesweeperAI():
    """
    Minesweeper game player
    """

    def __init__(self, height=8, width=8):

        # Set initial height and width
        self.height = height
        self.width = width

        # Keep track of which cells have been clicked on
        self.moves_made = set()

        # Keep track of cells known to be safe or mines
        self.mines = set()
        self.safes = set()

        # List of sentences about the game known to be true
        self.knowledge = []

    def mark_mine(self, cell):
        """
        Marks a cell as a mine, and updates all knowledge
        to mark that cell as a mine as well.
        """
        self.mines.add(cell)
        for sentence in self.knowledge:
            sentence.mark_mine(cell)

    def mark_safe(self, cell):
        """
        Marks a cell as safe, and updates all knowledge
        to mark that cell as safe as well.
        """
        self.safes.add(cell)
        for sentence in self.knowledge:
            sentence.mark_safe(cell)

    def add_knowledge(self, cell, count):
        """
        Called when the Minesweeper board tells us, for a given
        safe cell, how many neighboring cells have mines in them.

        This function should:
            1) mark the cell as a move that has been made
            2) mark the cell as safe
            3) add a new sentence to the AI's knowledge base
               based on the value of `cell` and `count`
            4) mark any additional cells as safe or as mines
               if it can be concluded based on the AI's knowledge base
            5) add any new sentences to the AI's knowledge base
               if they can be inferred from existing knowledge
        """
        # Record the move
        self.moves_made.add(cell)

        # Mark the cell as safe
        self.mark_safe(cell)

        # Create a new sentence from the neighbors of 'cell'
        neighbors = set()
        adjusted_count = count

        for i in range(cell[0] - 1, cell[0] + 2):         #loop through the rows around the cell (up row, same row, down row)
            for j in range(cell[1] - 1, cell[1] + 2):     #loop through the columns around the cell (left column, same column, right column)
                neighbor = (i, j)
                if neighbor == cell:                      #if neighbor is the cell itself, skip it
                    continue
                if 0 <= i < self.height and 0 <= j < self.width:    #if neighbor is within the bounds of the board.
                    if neighbor in self.mines:                      #if neighbor is already known to be a mine, decrease adjusted_count
                        adjusted_count -= 1
                    elif neighbor not in self.safes:                #if neighbor is not known to be safe, add it to the neighbors set
                        neighbors.add(neighbor)

        # Add the new sentence to knowledge base
        if neighbors:
            new_sentence = Sentence(neighbors, adjusted_count)
            if new_sentence not in self.knowledge:
                self.knowledge.append(new_sentence)

        #4) and 5) Keep inferring until no new information can be derived
        changed = True
        while changed:
            changed = False

            # Check for known mines and safes
            for sentence in self.knowledge:                         #loop through all sentences in the knowledge base
                for mine in set(sentence.known_mines()):            #loop through all cells known to be mines in the sentence
                    if mine not in self.mines:                      #if the mine is not already marked as a mine, mark it and set changed to True
                        self.mark_mine(mine)
                        changed = True

                for safe in set(sentence.known_safes()):            #loop through all cells known to be safe in the sentence
                    if safe not in self.safes:                      #if the safe cell is not already marked as safe, mark it and set changed to True
                        self.mark_safe(safe)
                        changed = True

            self.knowledge = [s for s in self.knowledge if len(s.cells) > 0]          #remove any sentences that have no cells left

            # Check for new sentences inferred from existing knowledge
            new_sentences = []
            for sentence1 in self.knowledge:                                                  #loop through all sentences in the knowledge base
                for sentence2 in self.knowledge:                                              #loop through all sentences in the knowledge base again to compare with sentence1
                    if sentence1 != sentence2 and sentence1.cells.issubset(sentence2.cells):  #if sentence1 is not the same as sentence2 and the cells in sentence1 are a subset of the cells in sentence2, we can infer a new sentence
                        diff_cells = sentence2.cells - sentence1.cells                        # the new sentence will have the CELLS that are in sentence2 but not in sentence1
                        diff_count = sentence2.count - sentence1.count                        # the new sentence will have the COUNT that is in sentence2 minus the count that is in sentence1

                        if diff_cells:                                                        
                            inferred = Sentence(diff_cells, diff_count)                       #if the inferred sentence is not already in the knowledge base and is not empty, add it to the list of new sentences
                            if inferred not in self.knowledge and inferred not in new_sentences:
                                new_sentences.append(inferred)

            if new_sentences:
                self.knowledge.extend(new_sentences)
                changed = True

    def make_safe_move(self):
        """
        Returns a safe cell to choose on the Minesweeper board.
        The move must be known to be safe, and not already a move
        that has been made.

        This function may use the knowledge in self.mines, self.safes
        and self.moves_made, but should not modify any of those values.
        """
        for cell in self.safes:
            if cell not in self.moves_made:
                return cell
        return None

    def make_random_move(self):
        """
        Returns a move to make on the Minesweeper board.
        Should choose randomly among cells that:
            1) have not already been chosen, and
            2) are not known to be mines
        """
        choices = []
        for i in range(self.height):
            for j in range(self.width):
                cell = (i, j)
                if cell not in self.moves_made and cell not in self.mines:
                    choices.append(cell)
        if len(choices) == 0:
            return None
        return random.choice(choices)

