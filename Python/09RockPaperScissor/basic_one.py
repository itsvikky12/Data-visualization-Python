print("Rock...")
print("Paper...")
print("Scissor...")

valid_moves = {"rock", "paper", "scissors"}
winning_moves = {
    ("rock", "scissors"),
    ("paper", "rock"),
    ("scissors", "paper"),
}

player_one = input("Player 1, make your move: ").strip().lower()
player_two = input("Player 2, make your move: ").strip().lower()

if player_one not in valid_moves or player_two not in valid_moves:
    print("Please enter rock, paper, or scissors.")
elif player_one == player_two:
    print("Draw")
elif (player_one, player_two) in winning_moves:
    print("Player 1 wins!")
else:
    print("Player 2 wins!")
