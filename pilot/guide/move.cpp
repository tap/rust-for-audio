#include <cassert>
#include <utility>
#include <vector>
int main() {
    std::vector<float> a{0.5f};
    auto&& alias = std::move(a);
    assert(&alias == &a && a.size() == 1);
    std::vector<float> b(std::move(a));
    assert(b.size() == 1 && b.front() == .5f);
    if (!a.empty()) (void)a.front();
}
