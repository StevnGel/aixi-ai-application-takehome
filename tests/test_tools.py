import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tools import calculate_sleep_metrics


class TestCalculateSleepMetrics:
    """测试 calculate_sleep_metrics 工具函数"""

    def test_sleep_duration_sufficient(self):
        """测试充足睡眠场景"""
        result = calculate_sleep_metrics("23:00", "07:00")
        assert result["sleep_duration_hours"] == 8.0
        assert result["sleep_efficiency_label"] == "充足"
        assert "睡眠时长良好" in result["recommendation_focus"]

    def test_sleep_duration_mildly_insufficient(self):
        """测试轻度睡眠不足场景"""
        result = calculate_sleep_metrics("00:00", "06:30")
        assert result["sleep_duration_hours"] == 6.5
        assert result["sleep_efficiency_label"] == "轻度不足"
        assert "略短" in result["recommendation_focus"]

    def test_sleep_duration_clearly_insufficient(self):
        """测试明显睡眠不足场景"""
        result = calculate_sleep_metrics("02:00", "07:00")
        assert result["sleep_duration_hours"] == 5.0
        assert result["sleep_efficiency_label"] == "明显不足"
        assert "严重偏短" in result["recommendation_focus"]

    def test_sleep_duration_severely_insufficient(self):
        """测试严重睡眠不足场景"""
        result = calculate_sleep_metrics("03:00", "06:00")
        assert result["sleep_duration_hours"] == 3.0
        assert result["sleep_efficiency_label"] == "严重不足"
        assert "极度不足" in result["recommendation_focus"]

    def test_standard_bedtime(self):
        """测试标准入睡时间"""
        result = calculate_sleep_metrics("22:30", "06:30")
        assert result["sleep_duration_hours"] == 8.0
        assert result["sleep_efficiency_label"] == "充足"

    def test_late_night_bedtime(self):
        """测试熬夜场景（凌晨入睡）"""
        result = calculate_sleep_metrics("01:00", "07:00")
        assert result["sleep_duration_hours"] == 6.0
        assert result["sleep_efficiency_label"] == "轻度不足"

    def test_short_sleep(self):
        """测试短时间睡眠"""
        result = calculate_sleep_metrics("23:30", "05:00")
        assert result["sleep_duration_hours"] == 5.5
        assert result["sleep_efficiency_label"] == "明显不足"
        assert "严重偏短" in result["recommendation_focus"]

    def test_boundary_7_5_hours(self):
        """测试边界值：7.5小时"""
        result = calculate_sleep_metrics("23:00", "06:30")
        assert result["sleep_duration_hours"] == 7.5
        assert result["sleep_efficiency_label"] == "充足"

    def test_boundary_6_hours(self):
        """测试边界值：6小时"""
        result = calculate_sleep_metrics("23:00", "05:00")
        assert result["sleep_duration_hours"] == 6.0
        assert result["sleep_efficiency_label"] == "轻度不足"

    def test_boundary_4_5_hours(self):
        """测试边界值：4.5小时"""
        result = calculate_sleep_metrics("23:00", "03:30")
        assert result["sleep_duration_hours"] == 4.5
        assert result["sleep_efficiency_label"] == "明显不足"

    def test_invalid_time_format(self):
        """测试无效时间格式"""
        with pytest.raises(ValueError):
            calculate_sleep_metrics("25:00", "07:00")

    def test_invalid_time_format_wake(self):
        """测试无效起床时间格式"""
        with pytest.raises(ValueError):
            calculate_sleep_metrics("23:00", "30:00")