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
        self.best_chosen: list[int]
        self.lasting_cheapest: list[list[int]]

    def fill(self, data: list[str]):
        self.C.clear()
        self.K.clear()
        for k in data:
            k_iter: map[int] = map(int, k.split())
            self.C.append(next(k_iter))
            self.K.append(list(k_iter))
        self.lasting_cheapest = [
            [cast(int, float("inf"))] * len(self.K[0]) for _ in range(len(self.K) + 1)
        ]
        for k in range(len(self.K) - 1, -1, -1):
            self.lasting_cheapest[k] = [
                min(a, b) for a, b in zip(self.lasting_cheapest[k + 1], self.K[k])
            ]

    def best_solution(self, data: list[str]) -> int:
        self.fill(data)
        return self.naive_recursive(self.K, self.C)

    def best_solution_klist(self, data: list[str]) -> list[int]:
        self.fill(data)
        return self.branching_and_bounding_klist(self.K, self.C)

    def travel_cost(self, C: list[int], current: int | None, next: int) -> int:
        return C[next] if current != next else 0

    def optimistic_bound(self, cur: list[int], rest: list[int], travel: int) -> int:
        """
        Pretend every undecided store can be visited for free: each product
        costs its cheapest price among the chosen ones and the undecided stores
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

        # 1: visit store, 2: skip store
        return min(
            C[k]
            + self.naive_recursive(
                K, C, k + 1, [min(a, b) for a, b in zip(selected, K[k])]
            ),
            self.naive_recursive(K, C, k + 1, selected),
        )

    def branching_and_bounding(
        self,
        K: list[list[int]],
        C: list[int],
        k: int = 0,
        best: int = 0,
        cur: list[int] | None = None,
        travel: int = 0,
    ) -> int:
        if cur is None:  # root call
            best = cast(int, float("inf"))
            cur = [cast(int, float("inf"))] * len(K[0])

        if self.optimistic_bound(cur, self.lasting_cheapest[k], travel) >= best:
            return best
        best = min(best, self.pessimistic_bound(cur, travel))
        if k == len(K):
            return best

        best = min(
            best,
            self.branching_and_bounding(
                K, C, k + 1, best, [min(a, b) for a, b in zip(cur, K[k])], travel + C[k]
            ),
        )
        best = min(
            best,
            self.branching_and_bounding(K, C, k + 1, best, cur, travel),
        )
        return best

    def bnb_sorted_branches(
        self,
        K: list[list[int]],
        C: list[int],
        i: int = 0,
        k: int | None = None,
        accum: int = 0,
    ):
        return []  # TODO: sorted about optimistic bound

    def branching_and_bounding_klist(
        self,
        K: list[list[int]],
        C: list[int],
        s: int = 0,
        best: int = 0,
        cur: list[int] | None = None,
        travel: int = 0,
        chosen: list[int] | None = None,
    ) -> list[int]:
        root = cur is None
        if cur is None or chosen is None:  # root call
            best = cast(int, float("inf"))
            self.best_chosen = []
            cur = [cast(int, float("inf"))] * len(K[0])
            chosen = []

        if self.optimistic_bound(cur, self.lasting_cheapest[s], travel) < best:
            pessimistic = self.pessimistic_bound(cur, travel)
            if pessimistic < best:
                best = pessimistic
                self.best_chosen = chosen[:]
            if s < len(K):
                # Visit store s
                with_s = [min(a, b) for a, b in zip(cur, K[s])]
                chosen.append(s)
                _ = self.branching_and_bounding_klist(
                    K, C, s + 1, best, with_s, travel + C[s], chosen
                )
                _ = chosen.pop()
                # Skip store s
                _ = self.branching_and_bounding_klist(
                    K, C, s + 1, best, cur, travel, chosen
                )

        if not root:
            return []
        return [
            min(self.best_chosen, key=lambda k: K[k][j]) + 1 for j in range(len(K[0]))
        ]

    def naive_recursive_klist(self) -> list[int]:
        return []
