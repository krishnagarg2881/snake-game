import sys
from snake import Snake
from food import Food, GoldenFood

def test_snake_movement():
    print("Testing Snake movement...")
    snake = Snake(grid_width=20, grid_height=20, grid_size=30)
    
    # Initial state assertions
    assert len(snake.body) == 3, f"Expected initial body length of 3, got {len(snake.body)}"
    head = snake.body[0]
    
    # Move right (initial direction)
    snake.move(grow=False)
    new_head = snake.body[0]
    assert new_head[0] == head[0] + 1 and new_head[1] == head[1], f"Expected moving right, head moved to {new_head}"
    assert len(snake.body) == 3, f"Expected body length of 3 after moving, got {len(snake.body)}"

    # Grow moving right
    snake.move(grow=True)
    assert len(snake.body) == 4, f"Expected body length of 4 after eating food, got {len(snake.body)}"
    
    # Change direction to UP and move
    snake.change_direction((0, -1))
    snake.move(grow=False)
    up_head = snake.body[0]
    assert up_head[0] == new_head[0] + 1 and up_head[1] == new_head[1] - 1, f"Expected head moving up, got {up_head}"
    
    print("-> Snake movement tests PASSED")

def test_snake_collisions():
    print("Testing Snake collisions...")
    # 1. Border Collision
    snake = Snake(grid_width=10, grid_height=10, grid_size=30)
    # Head starts at (2, 5). Move it off-screen to the left
    snake.reset()
    snake.body = [[0, 5], [1, 5], [2, 5]]
    snake.direction = (-1, 0)
    snake.next_direction = (-1, 0)
    
    snake.move(grow=False) # Head becomes (-1, 5)
    assert snake.check_collision() == True, "Expected wall collision check to return True"
    
    # 2. Self Collision
    snake = Snake(grid_width=10, grid_height=10, grid_size=30)
    # Arrange body so it can collide with itself
    # [3,3] -> [4,3] -> [4,4] -> [3,4] -> [3,3] (loop)
    snake.body = [
        [3, 3],
        [4, 3],
        [4, 4],
        [3, 4],
        [2, 4]
    ]
    # Head is at [3,3]. Next direction is DOWN (0, 1), which leads to [3, 4], which is in the body
    snake.direction = (0, 1)
    snake.next_direction = (0, 1)
    snake.move(grow=False) # Head becomes [3, 4]
    assert snake.check_collision() == True, "Expected self collision check to return True"

    print("-> Snake collision tests PASSED")

def test_food_spawning():
    print("Testing Food spawning...")
    snake = Snake(grid_width=5, grid_height=5, grid_size=30)
    food = Food(grid_width=5, grid_height=5, grid_size=30)
    
    # Occupy almost the whole board except 1 tile
    # Board is 5x5 = 25 tiles.
    snake.body = []
    for x in range(5):
        for y in range(5):
            if not (x == 4 and y == 4):
                snake.body.append([x, y])
                
    # Food must spawn at the only free spot: [4, 4]
    food.spawn(snake.body)
    assert food.position == [4, 4], f"Expected food to spawn at [4, 4], got {food.position}"
    
    print("-> Food spawning tests PASSED")

if __name__ == "__main__":
    try:
        test_snake_movement()
        test_snake_collisions()
        test_food_spawning()
        print("\nAll unit tests PASSED successfully!")
    except AssertionError as e:
        print(f"\nAssertion error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}", file=sys.stderr)
        sys.exit(1)
