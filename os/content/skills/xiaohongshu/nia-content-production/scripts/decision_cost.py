"""
混淆矩阵计算和模型成本比较工具
"""


def matrix(truth, pred):
    """
    计算混淆矩阵和相关指标

    >>> matrix([1, 1, 0, 0], [1, 0, 0, 1])
    {'tp': 1, 'fp': 1, 'tn': 1, 'fn': 1, 'accuracy': 0.5, 'recall': 0.5, 'precision': 0.5}

    >>> matrix([0, 0, 0], [0, 0, 0])
    {'tp': 0, 'fp': 0, 'tn': 3, 'fn': 0, 'accuracy': 1.0, 'recall': None, 'precision': None}

    >>> matrix([1], [0])
    {'tp': 0, 'fp': 0, 'tn': 0, 'fn': 1, 'accuracy': 0.0, 'recall': 0.0, 'precision': None}
    """
    if not isinstance(truth, list) or not isinstance(pred, list):
        raise ValueError("输入必须是列表")

    if not truth or not pred:
        raise ValueError("输入列表不能为空")

    if len(truth) != len(pred):
        raise ValueError("truth和pred长度必须相同")

    for i, (t, p) in enumerate(zip(truth, pred)):
        if type(t) is not int or type(p) is not int:
            raise ValueError(f"索引{i}处元素不是整数")
        if t not in (0, 1) or p not in (0, 1):
            raise ValueError(f"索引{i}处元素不是0或1")

    tp = sum(1 for t, p in zip(truth, pred) if t == 1 and p == 1)
    fp = sum(1 for t, p in zip(truth, pred) if t == 0 and p == 1)
    tn = sum(1 for t, p in zip(truth, pred) if t == 0 and p == 0)
    fn = sum(1 for t, p in zip(truth, pred) if t == 1 and p == 0)

    total = tp + fp + tn + fn
    accuracy = (tp + tn) / total
    recall = tp / (tp + fn) if (tp + fn) > 0 else None
    precision = tp / (tp + fp) if (tp + fp) > 0 else None

    return {
        'tp': tp, 'fp': fp, 'tn': tn, 'fn': fn,
        'accuracy': accuracy, 'recall': recall, 'precision': precision
    }


def compare(a, b, miss_cost, false_cost):
    """
    比较两个模型的业务成本

    >>> a = matrix([1, 1, 0, 0], [1, 0, 0, 1])
    >>> b = matrix([1, 1, 0, 0], [1, 1, 0, 0])
    >>> compare(a, b, 10, 1)
    (11, 0)
    """
    import math
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in (miss_cost, false_cost)):
        raise ValueError("Use finite numeric costs")
    required = {'tp', 'fp', 'tn', 'fn'}
    if any(not isinstance(d, dict) or any(type(d.get(k)) is not int or d[k] < 0 for k in required) for d in (a,b)):
        raise ValueError("输入字典缺少必要的键")

    if a['tp'] + a['fn'] != b['tp'] + b['fn'] or a['fp'] + a['tn'] != b['fp'] + b['tn']:
        raise ValueError("两个模型的真实类别分布不同")

    if miss_cost < 0 or false_cost < 0:
        raise ValueError("成本参数不能为负")

    cost_a = a['fn'] * miss_cost + a['fp'] * false_cost
    cost_b = b['fn'] * miss_cost + b['fp'] * false_cost

    return (cost_a, cost_b)


if __name__ == '__main__':
    import doctest
    doctest.testmod()
