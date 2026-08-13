import numpy as np
from typing import Dict, Any, List
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler


class AnalysisTools:
    @staticmethod
    def trend_analysis(data: List[float], timestamps: List[str] = None) -> Dict[str, Any]:
        if not data:
            return {"error": "数据为空"}
        n = len(data)
        x = np.arange(n).reshape(-1, 1)
        y = np.array(data).reshape(-1, 1)

        model = LinearRegression()
        model.fit(x, y)
        slope = model.coef_[0][0]
        r2 = model.score(x, y)

        if slope > 0.01:
            direction = "上升"
        elif slope < -0.01:
            direction = "下降"
        else:
            direction = "平稳"

        trend_line = model.predict(x).flatten().tolist()

        return {
            "analysis_type": "trend",
            "direction": direction,
            "slope": float(slope),
            "r_squared": float(r2),
            "trend_line": trend_line,
            "summary": f"数据呈{direction}趋势，趋势强度 R²={r2:.3f}",
            "chart_suggestion": "line_chart"
        }

    @staticmethod
    def cycle_analysis(data: List[float], period: int = None) -> Dict[str, Any]:
        if not data or len(data) < 4:
            return {"error": "数据不足"}
        n = len(data)
        if period is None:
            period = max(2, n // 4)

        fft = np.fft.fft(data)
        freqs = np.fft.fftfreq(n)
        power = np.abs(fft) ** 2
        positive_freqs = freqs[:n // 2]
        positive_power = power[:n // 2]

        dominant_idx = np.argmax(positive_power[1:]) + 1
        dominant_freq = positive_freqs[dominant_idx]
        dominant_period = 1.0 / dominant_freq if dominant_freq > 0 else float('inf')

        return {
            "analysis_type": "cycle",
            "dominant_period": float(dominant_period),
            "dominant_power": float(positive_power[dominant_idx]),
            "has_cycle": dominant_period < n / 2,
            "summary": f"检测到主要周期约为 {dominant_period:.1f} 个时间单位" if dominant_period < n / 2 else "未检测到明显周期",
            "chart_suggestion": "line_chart_with_cycle"
        }

    @staticmethod
    def anomaly_detection(data: List[float], method: str = "zscore",
                          threshold: float = 3.0) -> Dict[str, Any]:
        if not data:
            return {"error": "数据为空"}
        arr = np.array(data)
        mean = np.mean(arr)
        std = np.std(arr)

        anomalies = []
        if method == "zscore":
            if std > 0:
                z_scores = (arr - mean) / std
                anomalies = np.where(np.abs(z_scores) > threshold)[0].tolist()
        elif method == "iqr":
            q1 = np.percentile(arr, 25)
            q3 = np.percentile(arr, 75)
            iqr = q3 - q1
            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr
            anomalies = np.where((arr < lower) | (arr > upper))[0].tolist()

        anomaly_values = [float(arr[i]) for i in anomalies]

        return {
            "analysis_type": "anomaly",
            "method": method,
            "anomaly_count": len(anomalies),
            "anomaly_indices": anomalies,
            "anomaly_values": anomaly_values,
            "mean": float(mean),
            "std": float(std),
            "summary": f"检测到 {len(anomalies)} 个异常值" if anomalies else "未检测到异常值",
            "chart_suggestion": "scatter_with_anomalies"
        }

    @staticmethod
    def correlation_analysis(x: List[float], y: List[float]) -> Dict[str, Any]:
        if len(x) != len(y) or len(x) < 3:
            return {"error": "数据不足或长度不一致"}

        x_arr = np.array(x)
        y_arr = np.array(y)

        pearson_r, pearson_p = stats.pearsonr(x_arr, y_arr)
        spearman_r, spearman_p = stats.spearmanr(x_arr, y_arr)

        abs_r = abs(pearson_r)
        if abs_r > 0.7:
            strength = "强"
        elif abs_r > 0.4:
            strength = "中等"
        else:
            strength = "弱"

        direction = "正" if pearson_r > 0 else "负"

        return {
            "analysis_type": "correlation",
            "pearson_r": float(pearson_r),
            "pearson_p_value": float(pearson_p),
            "spearman_r": float(spearman_r),
            "spearman_p_value": float(spearman_p),
            "strength": strength,
            "direction": direction,
            "significant": pearson_p < 0.05,
            "summary": f"{strength}{direction}相关 (Pearson r={pearson_r:.3f}, p={pearson_p:.3f})",
            "chart_suggestion": "scatter_with_regression"
        }

    @staticmethod
    def causal_analysis(data: Dict[str, List[float]], target: str) -> Dict[str, Any]:
        if target not in data:
            return {"error": f"目标字段 {target} 不存在"}
        target_data = np.array(data[target])
        factors = {k: np.array(v) for k, v in data.items() if k != target}

        contributions = {}
        for factor_name, factor_data in factors.items():
            if len(factor_data) == len(target_data):
                r, p = stats.pearsonr(factor_data, target_data)
                contributions[factor_name] = {
                    "correlation": float(r),
                    "p_value": float(p),
                    "contribution": float(abs(r))
                }

        sorted_factors = sorted(
            contributions.items(),
            key=lambda x: x[1]["contribution"],
            reverse=True
        )

        return {
            "analysis_type": "causal",
            "target": target,
            "factors": dict(sorted_factors),
            "top_factors": [
                {"name": name, "contribution": info["contribution"], "correlation": info["correlation"]}
                for name, info in sorted_factors[:5]
            ],
            "summary": f"对 {target} 影响最大的因素是: {', '.join([f[0] for f in sorted_factors[:3]])}",
            "chart_suggestion": "bar_chart"
        }


analysis_tools = AnalysisTools()