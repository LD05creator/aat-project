#include <stdlib.h>
#include <time.h>
#include <string.h>
#include <stdio.h>

#define SIZE 4
#define HIGHSCORE_FILE "2048_highscore.txt"

static int board[SIZE][SIZE];
static int score = 0;
static int high_score = 0;
static int game_won = 0;
static int game_over = 0;

/* ---------- HIGH SCORE ---------- */

static void load_high_score(void) {
    FILE *f = fopen(HIGHSCORE_FILE, "r");
    if (f) {
        fscanf(f, "%d", &high_score);
        fclose(f);
    } else {
        high_score = 0;
    }
}

static void save_high_score(void) {
    FILE *f = fopen(HIGHSCORE_FILE, "w");
    if (f) {
        fprintf(f, "%d\n", high_score);
        fclose(f);
    }
}

/* ---------- GAME STATE CHECKS ---------- */

static void check_win(void) {
    for (int i = 0; i < SIZE; i++)
        for (int j = 0; j < SIZE; j++)
            if (board[i][j] == 2048)
                game_won = 1;
}

static int has_empty_cell(void) {
    for (int i = 0; i < SIZE; i++)
        for (int j = 0; j < SIZE; j++)
            if (board[i][j] == 0)
                return 1;
    return 0;
}

static int can_merge(void) {
    for (int i = 0; i < SIZE; i++)
        for (int j = 0; j < SIZE - 1; j++)
            if (board[i][j] == board[i][j + 1])
                return 1;

    for (int j = 0; j < SIZE; j++)
        for (int i = 0; i < SIZE - 1; i++)
            if (board[i][j] == board[i + 1][j])
                return 1;

    return 0;
}

static void check_game_over(void) {
    if (!has_empty_cell() && !can_merge())
        game_over = 1;
}

/* ---------- INTERNAL HELPERS ---------- */

static void compressLine(int line[SIZE]) {
    int tmp[SIZE] = {0};
    int idx = 0;
    for (int i = 0; i < SIZE; i++)
        if (line[i] != 0)
            tmp[idx++] = line[i];
    memcpy(line, tmp, sizeof(tmp));
}

static int mergeLine(int line[SIZE]) {
    int gained = 0;
    for (int i = 0; i < SIZE - 1; i++) {
        if (line[i] != 0 && line[i] == line[i + 1]) {
            line[i] *= 2;
            gained += line[i];
            line[i + 1] = 0;
            i++;
        }
    }
    return gained;
}

static int processLine(int line[SIZE]) {
    int original[SIZE];
    memcpy(original, line, sizeof(original));

    compressLine(line);
    score += mergeLine(line);
    compressLine(line);

    if (score > high_score) {
        high_score = score;
        save_high_score();
    }

    return memcmp(original, line, sizeof(original)) != 0;
}

static void reverseLine(int line[SIZE]) {
    for (int i = 0; i < SIZE / 2; i++) {
        int tmp = line[i];
        line[i] = line[SIZE - 1 - i];
        line[SIZE - 1 - i] = tmp;
    }
}

static void addRandomTile(void) {
    int empty[SIZE * SIZE][2];
    int count = 0;

    for (int i = 0; i < SIZE; i++)
        for (int j = 0; j < SIZE; j++)
            if (board[i][j] == 0) {
                empty[count][0] = i;
                empty[count][1] = j;
                count++;
            }

    if (count == 0) return;

    int choice = rand() % count;
    board[empty[choice][0]][empty[choice][1]] =
        (rand() % 10 == 0) ? 4 : 2;
}

/* ---------- PUBLIC API ---------- */

void init_game(void) {
    memset(board, 0, sizeof(board));
    score = 0;
    game_won = 0;
    game_over = 0;
    load_high_score();
    srand((unsigned int)time(NULL));
    addRandomTile();
    addRandomTile();
}

static void post_move_checks(void) {
    check_win();
    check_game_over();
}

int move_left(void) {
    if (game_over || game_won) return 0;
    int moved = 0;
    for (int i = 0; i < SIZE; i++)
        if (processLine(board[i])) moved = 1;
    if (moved) addRandomTile();
    post_move_checks();
    return moved;
}

int move_right(void) {
    if (game_over || game_won) return 0;
    int moved = 0;
    for (int i = 0; i < SIZE; i++) {
        reverseLine(board[i]);
        if (processLine(board[i])) moved = 1;
        reverseLine(board[i]);
    }
    if (moved) addRandomTile();
    post_move_checks();
    return moved;
}

int move_up(void) {
    if (game_over || game_won) return 0;
    int moved = 0;
    for (int col = 0; col < SIZE; col++) {
        int line[SIZE];
        for (int row = 0; row < SIZE; row++)
            line[row] = board[row][col];

        if (processLine(line)) moved = 1;

        for (int row = 0; row < SIZE; row++)
            board[row][col] = line[row];
    }
    if (moved) addRandomTile();
    post_move_checks();
    return moved;
}

int move_down(void) {
    if (game_over || game_won) return 0;
    int moved = 0;
    for (int col = 0; col < SIZE; col++) {
        int line[SIZE];
        for (int row = 0; row < SIZE; row++)
            line[row] = board[row][col];

        reverseLine(line);
        if (processLine(line)) moved = 1;
        reverseLine(line);

        for (int row = 0; row < SIZE; row++)
            board[row][col] = line[row];
    }
    if (moved) addRandomTile();
    post_move_checks();
    return moved;
}

/* ---------- STATUS FUNCTIONS ---------- */

int* get_board(void) {
    return &board[0][0];
}

int get_score(void) {
    return score;
}

int get_high_score(void) {
    return high_score;
}

int is_game_won(void) {
    return game_won;
}

int is_game_over(void) {
    return game_over;
}
