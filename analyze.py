"""Local CSV analysis. Never print the input path or coordinates."""
import argparse
import csv
import math
from track_geo import validate_lon_lat
from track_clean import clean_track
from track_metrics import compute_metrics


def analyze(stream):
    rows = csv.DictReader(stream)
    if rows.fieldnames != ['lon', 'lat', 'time_s']:
        raise ValueError('header')
    points, times = [], []
    for row in rows:
        seconds = float(row['time_s'])
        if not math.isfinite(seconds * 1000) or seconds < 0 or (times and seconds <= times[-1]):
            raise ValueError('time')
        points.append(validate_lon_lat(row['lon'], row['lat']))
        times.append(seconds)
    clean = clean_track(points)
    # Keep total recording time including any stationary samples removed.
    metrics = compute_metrics(clean.points, [0, (times[-1] - times[0]) * 1000])
    return metrics, clean.removed_count


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='离线轨迹分析')
    parser.add_argument('csv_file')
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding='utf-8-sig', newline='') as stream:
            m, removed = analyze(stream)
    except (OSError, TypeError, ValueError, csv.Error, OverflowError):
        parser.error('无法分析。请检查文件、表头、坐标和时间，清洗后至少需要两个有效点。')
    pace = m.pace_str if m.distance_m else '无'
    print(f'保留 {m.point_count} 点，剔除 {removed} 点')
    print(f'距离 {m.distance_m:.2f} 米，总时长 {m.elapsed_s:.2f} 秒')
    print(f'平均速度 {m.avg_speed_mps:.2f} 米/秒，配速 {pace} /公里')
