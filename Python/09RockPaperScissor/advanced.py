import random

print("Rock...")
print("Paper...")
print("Scissor...")

options = ("rock", "paper", "scissors")
winning_moves = {
    ("rock", "scissors"),
    ("paper", "rock"),
    ("scissors", "paper"),
}
player = input("Enter rock, paper, or scissors: ").strip().lower()

if player not in options:
    print("Invalid move. Please enter rock, paper, or scissors.")
else:
    computer = random.choice(options)
    print(f"You chose {player}; the computer chose {computer}.")

    if player == computer:
        print("Draw")
    elif (player, computer) in winning_moves:
        print("You win!")
    else:
        print("Computer wins!")
