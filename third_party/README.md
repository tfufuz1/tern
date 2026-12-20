# third_party

Place the Rattle checkout here as `rattle_checkout/` (commit 3237c1496bb7566637d2bacf51c67d8c984d4e56):

    git clone https://github.com/anthropics/rattle third_party/rattle_checkout
    git -C third_party/rattle_checkout checkout 3237c1496bb7566637d2bacf51c67d8c984d4e56
    (cd third_party/rattle_checkout/rattle && ./bootstrap.sh)   # 4-6 h, 32 GiB RAM, see rattle/README.md

Not included in the ZIP. Nothing in this workspace was built against it (Mode D).
