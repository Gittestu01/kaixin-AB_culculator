"""
AB测试样本量计算器 - 计算逻辑模块
提供比例和均值两种指标类型的样本量计算功能
"""

import math
from scipy import stats


class SampleSizeCalculator:
    """
    AB测试样本量计算器
    
    支持比例和均值两种指标类型的样本量计算
    """
    
    def __init__(self, significance_level: float = 0.05, power: float = 0.8):
        """
        初始化计算器
        
        Args:
            significance_level: 显著性水平（α），默认0.05
            power: 统计功效（1-β），默认0.8
        """
        self.significance_level = significance_level
        self.power = power
    
    def _get_z_score(self, probability: float) -> float:
        """
        计算Z值（标准正态分布的分位数）
        使用Acklam算法，与JavaScript版本保持一致
        
        Args:
            probability: 概率值（0-1之间）
            
        Returns:
            Z值
        """
        # 边界检查
        if probability <= 0 or probability >= 1:
            raise ValueError(f'概率值必须在0和1之间: {probability}')
        
        # 对于常见的概率值，使用精确值以提高性能和准确性
        z_scores = {
            0.5: 0,
            0.6: 0.253347,
            0.7: 0.524401,
            0.75: 0.674490,
            0.8: 0.841621,
            0.85: 1.036433,
            0.9: 1.281552,
            0.95: 1.644854,
            0.975: 1.959964,
            0.99: 2.326348,
            0.995: 2.575829
        }
        
        # 如果概率值在预定义列表中，直接返回
        if probability in z_scores:
            return z_scores[probability]
        
        # 使用Acklam算法（与JavaScript版本一致）
        a0 = 2.50662823884
        a1 = -18.61500062529
        a2 = 41.39119773534
        a3 = -25.44106049637
        b1 = -8.47351093090
        b2 = 23.08336743743
        b3 = -21.06224101826
        b4 = 3.13082909833
        c0 = -2.78718931138
        c1 = -2.29796479134
        c2 = 4.85014127135
        c3 = 2.32121276858
        d1 = 3.54388924762
        d2 = 1.63706781897
        
        if probability > 0.42:
            r = math.sqrt(-math.log(1 - probability))
            if not math.isfinite(r):
                return 3.0 if probability > 0.5 else -3.0
            numerator = ((((a3 * r + a2) * r) + a1) * r) + a0
            denominator = (((((b4 * r + b3) * r) + b2) * r) + b1) * r + 1
            y = numerator / denominator
        else:
            r = probability * probability
            numerator = probability * (((((c3 * r + c2) * r) + c1) * r) + c0)
            denominator = ((((d2 * r + d1) * r) + 1) * r + 1)
            y = numerator / denominator
        
        # 检查结果是否有效
        if not math.isfinite(y):
            return 1.96 if probability > 0.5 else -1.96
        
        return y
    
    def calculate_proportion_sample_size(
        self,
        baseline: float,
        mde: float,
        k: float = 1.0
    ) -> int:
        """
        计算比例类型指标的样本量
        
        与JavaScript版本的calculateProportionSampleSize函数保持一致
        
        Args:
            baseline: 基准值（0-1之间）
            mde: 最小可检测效应（作为基准值的比例）
            k: 实验组与对照组的流量比例，默认1.0
            
        Returns:
            对照组所需的样本量
        """
        z_alpha = self._get_z_score(1 - self.significance_level / 2)  # 双侧检验
        z_beta = self._get_z_score(self.power)
        
        variance = baseline * (1 - baseline)
        delta = baseline * mde
        treatment_rate = baseline + delta
        treatment_variance = treatment_rate * (1 - treatment_rate)
        
        n = ((1/k * treatment_variance + variance) * math.pow(z_alpha + z_beta, 2)) / math.pow(delta, 2)
        return math.ceil(n)
    
    def calculate_mean_sample_size(
        self,
        baseline: float,
        variance: float,
        mde: float,
        k: float = 1.0
    ) -> int:
        """
        计算均值类型指标的样本量
        
        与JavaScript版本的calculateMeanSampleSize函数保持一致
        
        Args:
            baseline: 基准值（均值）
            variance: 方差
            mde: 最小可检测效应（作为基准值的比例）
            k: 实验组与对照组的流量比例，默认1.0
            
        Returns:
            对照组所需的样本量
        """
        z_alpha = self._get_z_score(1 - self.significance_level / 2)  # 双侧检验
        z_beta = self._get_z_score(self.power)
        
        effect_size = mde * baseline
        
        n = ((1 + 1/k) * math.pow(z_alpha + z_beta, 2) * variance) / math.pow(effect_size, 2)
        return math.ceil(n)

