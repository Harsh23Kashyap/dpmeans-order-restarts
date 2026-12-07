#!/bin/sh
# Downloads the 8 Table 1 inputs into cache/datasets/uci/ two levels above the package folder and checks each sha256.
set -eu
D="$(cd "$(dirname "$0")/../../.." && pwd)/cache/datasets/uci"
mkdir -p "$D"
cd "$D"
get() { [ -f "$1" ] || curl -fsSL -o "$1" "$2"; }
get 109.zip https://archive.ics.uci.edu/static/public/109/wine.zip
get 53.zip https://archive.ics.uci.edu/static/public/53/iris.zip
get 91.zip "https://archive.ics.uci.edu/static/public/91/soybean+small.zip"
get 19.zip "https://archive.ics.uci.edu/static/public/19/car+evaluation.zip"
get 12.zip "https://archive.ics.uci.edu/static/public/12/balance+scale.zip"
get 14.zip "https://archive.ics.uci.edu/static/public/14/breast+cancer.zip"
get 149.zip "https://archive.ics.uci.edu/static/public/149/statlog+vehicle+silhouettes.zip"
get pima-openml37.arff https://openml.org/data/v1/download/37/diabetes.arff
shasum -a 256 -c <<SUMS
2bae62c4481220623579d4c4fb36b55652b6b75e06e49fa1981b8198362dfdab  109.zip
d11fe30213d36434a0879aab7cb00ce3c812eb7ba2495874438abff7b7b762e9  53.zip
d43a282da82eeb4f93b7c98dbe1dbfee98fe533274b0e12f838fda1fac8d5270  91.zip
1559d51dcf327f4f8c71b711ceed7fd95a382fc8d8e1998667f4f23b82860403  19.zip
4f8ec31ea68c2f9e63f397b4c24cc1e345022b6886ab8f1bd69dd359b230125e  12.zip
28062914fae034311a75eb061ef30d4d968fb1744dad49568c35b72dcf828de4  14.zip
66ca807d5be5e3403cf035a579e85113880c3019d6cde825670deff05a4a71e0  149.zip
4eddd5b2b64679e8888348e306520a393d6a28e1ddc9643cfb76fc5d912d6d40  pima-openml37.arff
SUMS
