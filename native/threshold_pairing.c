/* Exhaustive integer check of the open spin chain at g=N/(N+1).
 *
 * Build: cc -std=c17 -O2 -Wall -Wextra -Wpedantic -Werror threshold_pairing.c -o threshold_pairing
 * Run:   ./threshold_pairing 12
 * Fault control: ./threshold_pairing 8 --flip-v1 (must exit 1).
 *
 * Bit j-1 of a basis index is the spin at site j. Z has eigenvalue +1
 * on bit zero. K=(N+1)H and D=2||v||R, with v_j=j, u_j=N+1-j.
 */

#include <stdio.h>
#include <string.h>

enum { MAX_SITES = 12, MAX_STATES = 1U << MAX_SITES };

typedef enum { HAMILTONIAN, RAISING, TRANSPOSE } Operator;

typedef struct {
    int sites;
    unsigned states;
    int diagonal[MAX_STATES];
    int raising[MAX_STATES][MAX_SITES];
} Chain;

typedef struct {
    unsigned row;
    int coefficient;
} Term;

/* One residual column and N nonzero candidates per basis state. */
static Chain chain;
static long residual[MAX_STATES];

static void prepare_chain(int sites, int flip_v1)
{
    chain.sites = sites;
    chain.states = 1U << sites;
    for (unsigned x = 0; x < chain.states; ++x) {
        int prefix = 1;
        int magnetization = 0;
        for (int site = 0; site < sites; ++site) {
            const int z = (x & (1U << site)) == 0U ? 1 : -1;
            const int u = sites - site;
            const int v = flip_v1 && site == 0 ? -1 : site + 1;
            chain.raising[x][site] = prefix * (u + v * z);
            prefix *= z;
            magnetization += z;
        }
        chain.diagonal[x] = -sites * magnetization;
    }
}

/* K has one diagonal and N-1 neighboring-pair flips. D and D^T each
 * flip one spin. For the transpose read the coefficient from the opposite
 * endpoint of that very edge, avoiding a separate transposition formula. */
static Term term(Operator op, unsigned x, int index)
{
    if (op == HAMILTONIAN) {
        if (index == 0) {
            return (Term){x, chain.diagonal[x]};
        }
        return (Term){x ^ (3U << (index - 1)), -(chain.sites + 1)};
    }
    const unsigned row = x ^ (1U << index);
    const unsigned source = op == TRANSPOSE ? row : x;
    return (Term){row, chain.raising[source][index]};
}

static void add_product(Operator left, Operator right, unsigned x, int sign)
{
    for (int j = 0; j < chain.sites; ++j) {
        const Term first = term(right, x, j);
        if (first.coefficient == 0) {
            continue;
        }
        for (int i = 0; i < chain.sites; ++i) {
            const Term second = term(left, first.row, i);
            residual[second.row] += (long)sign * first.coefficient * second.coefficient;
        }
    }
}

/* A successful comparison leaves residual identically zero for the next
 * calculation. Every entry is read, including destinations with zero RHS.
 * With N<=12, at most 2*N^2 terms of size <=144*13 plus the RHS occur
 * per commutator entry; signed long (at least 32 bits in C17) suffices. */
static int zero_column(const char *identity, unsigned source)
{
    for (unsigned row = 0; row < chain.states; ++row) {
        if (residual[row] != 0L) {
            fprintf(stderr, "FAIL N=%d identity=%s source=%u target=%u residual=%ld\n",
                    chain.sites, identity, source, row, residual[row]);
            return 0;
        }
    }
    return 1;
}

static int check_chain(void)
{
    long car_constant = 0;
    for (int j = 1; j <= chain.sites; ++j) {
        car_constant += 4L * j * j;
    }
    for (unsigned x = 0; x < chain.states; ++x) {
        add_product(HAMILTONIAN, RAISING, x, 1);
        add_product(RAISING, HAMILTONIAN, x, -1);
        for (int j = 0; j < chain.sites; ++j) {
            const Term d = term(RAISING, x, j);
            residual[d.row] -= 2L * d.coefficient;
        }
        if (!zero_column("[K,D]-2D", x)) {
            return 0;
        }

        add_product(RAISING, RAISING, x, 1);
        if (!zero_column("D^2", x)) {
            return 0;
        }

        add_product(RAISING, TRANSPOSE, x, 1);
        add_product(TRANSPOSE, RAISING, x, 1);
        residual[x] -= car_constant;
        if (!zero_column("DD^T+D^TD-4*sum(j^2)*I", x)) {
            return 0;
        }
    }

    printf("N=%d states=%u checked every column using exact integers\n", chain.sites, chain.states);
    printf("PASS [K,D]=2D\nPASS D^2=0\nPASS DD^T+D^TD=%ld I\n", car_constant);
    return 1;
}

static int parse_sites(const char *text)
{
    int value = 0;
    for (const char *p = text; *p != '\0'; ++p) {
        if (*p < '0' || *p > '9') {
            return 0;
        }
        value = 10 * value + (*p - '0');
        if (value > MAX_SITES) {
            return 0;
        }
    }
    return value;
}

static void usage(FILE *stream, const char *program)
{
    fprintf(stream, "Usage: %s [N] [--flip-v1]\n"
                    "N is an integer from 1 through 12 (default 8).\n"
                    "--flip-v1 reverses v_1 as a negative control; expected exit 1.\n",
            program);
}

int main(int argc, char **argv)
{
    int sites = 8;
    int size_given = 0;
    int flip_v1 = 0;
    if (argc == 2 && strcmp(argv[1], "--help") == 0) {
        usage(stdout, argv[0]);
        return 0;
    }
    for (int i = 1; i < argc; ++i) {
        if (strcmp(argv[i], "--flip-v1") == 0 && !flip_v1) {
            flip_v1 = 1;
        } else if (!size_given && (sites = parse_sites(argv[i])) != 0) {
            size_given = 1;
        } else {
            usage(stderr, argv[0]);
            return 2;
        }
    }
    prepare_chain(sites, flip_v1);
    return check_chain() ? 0 : 1;
}
