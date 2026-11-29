"""
In a cost-saving and expense-optimization context,
we want to minimize the total cost of acquiring N
necessary products, which can be purchased at any of
the K available supermarkets.

Each supermarket k has the following characteristics:
  - Fixed travel cost (c_k): every time we decide to
    buy at a supermarket, we must assume a fixed cost
    associated with traveling there. This cost is paid
    only once per supermarket, regardless of the
    number of products we buy there. Therefore, if we
    purchase several products at the same store, they
    are all bought in a single trip.
  - Product prices (p_ki): each supermarket offers a
    specific price for each product i, which may vary
    between stores.

Objective: determine which products should be
purchased at each supermarket to minimize the total
purchase cost, taking into account both the individual
prices of the products and the fixed travel costs to
the selected supermarkets.

For the a solution function, parameters are:
  K: vector of supermarkets with product prices
  C: cost of traveling to a supermarket
  k: current supermarket
"""

# problem id: P101
from typing import cast


class OptimalShoppingList:
    def __init__(self):
        self.C: list[int] = []
        self.K: list[list[int]] = []
        self.best: int
        self.rest: list[list[int]] = []
        self.best_chosen: list[int]

    def fill(self, data: list[str]):
        self.C.clear()
        self.K.clear()
        for k in data:
            k_iter: map[int] = map(int, k.split())
            self.C.append(next(k_iter))
            self.K.append(list(k_iter))

        # TODO: probably remove
        self.best = cast(int, float("inf"))

    def best_solution(self, data: list[str]) -> int:
        self.fill(data)
        return self.naive_recursive(self.K, self.C)

    def best_solution_klist(self, data: list[str]) -> list[int]:
        self.fill(data)
        return self.branching_and_bounding_klist(self.K, self.C)

    def travel_cost(self, C: list[int], current: int | None, next: int) -> int:
        return C[next] if current != next else 0

    def cheapest_from(self, K: list[list[int]]) -> list[list[int]]:
        """
        rest[s][j] = cheapest price of product j among stores s..len(K)-1,
        rest[len(K)] is all inf because there are no stores left to choose
        """
        inf = cast(int, float("inf"))
        rest: list[list[int]] = [[inf] * len(K[0]) for _ in range(len(K) + 1)]
        for s in range(len(K) - 1, -1, -1):
            rest[s] = [min(a, b) for a, b in zip(rest[s + 1], K[s])]
        return rest

    def optimistic_bound(self, cur: list[int], rest: list[int], travel: int) -> int:
        """
        Pretend every undecided store can be visited for free: each product
        costs its cheapest price among the chosen and the undecided stores
        """
        return travel + sum(min(a, b) for a, b in zip(cur, rest))

    def pessimistic_bound(self, cur: list[int], travel: int) -> int:
        """
        Feasible solution: stop choosing stores and buy every product at the
        cheapest of the stores already chosen (inf if none chosen yet)
        """
        return travel + sum(cur)

    # ------------- Implementations -------------

    def naive_recursive(
        self,
        K: list[list[int]],
        C: list[int],
        k: int = 0,
        selected: list[int] | None = None,
    ) -> int:
        if selected is None:  # Root call
            selected = [cast(int, float("inf")) for _ in range(len(K[0]))]

        if k >= len(K):
            return 0 if not k else sum(selected)

        return min(
            self.naive_recursive(K, C, k + 1, selected),
            C[k]
            + self.naive_recursive(
                K, C, k + 1, [min(a, b) for a, b in zip(selected, K[k])]
            ),
        )

    def branching_and_bounding(
        self,
        K: list[list[int]],
        C: list[int],
        s: int = 0,
        cur: list[int] | None = None,
        travel: int = 0,
    ) -> int:
        if cur is None:  # root call
            self.best = cast(int, float("inf"))
            self.rest = self.cheapest_from(K)
            cur = [cast(int, float("inf"))] * len(K[0])

        if self.optimistic_bound(cur, self.rest[s], travel) >= self.best:
            return self.best
        self.best = min(self.best, self.pessimistic_bound(cur, travel))
        if s == len(K):
            return self.best

        # Visit store s
        with_s = [min(a, b) for a, b in zip(cur, K[s])]
        _ = self.branching_and_bounding(K, C, s + 1, with_s, travel + C[s])
        # Skip store s
        _ = self.branching_and_bounding(K, C, s + 1, cur, travel)

        return self.best

    def bnb_sorted_branches(
        self,
        K: list[list[int]],
        C: list[int],
        i: int = 0,
        k: int | None = None,
        accum: int = 0,
    ):
        if i >= len(K[0]):
            return 0
        best: int = cast(int, float("inf"))
        # TODO: branches must be ordered by the optimistic bound, not like this
        branches: list[int] = [
            K[l][i] + self.travel_cost(C, k, l) for l in range(len(K))
        ]
        branches.sort()

        # TODO: explore the best branches first
        for expected in branches:
            pass

        return best

    def branching_and_bounding_klist(
        self,
        K: list[list[int]],
        C: list[int],
        s: int = 0,
        cur: list[int] | None = None,
        travel: int = 0,
        chosen: list[int] | None = None,
    ) -> list[int]:
        root = cur is None
        if cur is None or chosen is None:  # root call
            self.best = cast(int, float("inf"))
            self.rest = self.cheapest_from(K)
            self.best_chosen = []
            cur = [cast(int, float("inf"))] * len(K[0])
            chosen = []

        if self.optimistic_bound(cur, self.rest[s], travel) < self.best:
            pessimistic = self.pessimistic_bound(cur, travel)
            if pessimistic < self.best:
                self.best = pessimistic
                self.best_chosen = chosen[:]
            if s < len(K):
                # Visit store s
                with_s = [min(a, b) for a, b in zip(cur, K[s])]
                chosen.append(s)
                _ = self.branching_and_bounding_klist(
                    K, C, s + 1, with_s, travel + C[s], chosen
                )
                _ = chosen.pop()
                # Skip store s
                _ = self.branching_and_bounding_klist(K, C, s + 1, cur, travel, chosen)

        if not root:
            return []
        return [
            min(self.best_chosen, key=lambda k: K[k][j]) + 1 for j in range(len(K[0]))
        ]

    def naive_recursive_klist(self) -> list[int]:
        return []
