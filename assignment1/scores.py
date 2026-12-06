import argparse
import math
from statistics import mean
from common import fetch_records, output_path, required_text
def run(url, chart):
    records = fetch_records(url)
    if not records:
        raise ValueError('Cannot calculate an average for an empty dataset')
    names, scores = [], []
    for record in records:
        names.append(required_text(record, 'name'))
        score = record.get('score')
        if type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 100:
            raise ValueError('score must be a finite number between 0 and 100')
        scores.append(score)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    average = mean(scores)
    fig, ax = plt.subplots(figsize=(max(7, len(names) * 0.6), 5))
    ax.bar(range(len(names)), scores, color='#2476a8')
    ax.set_xticks(range(len(names)), names, rotation=30, ha='right')
    ax.axhline(average, color='#c44932', linestyle='--', label=f'Average: {average:.2f}')
    ax.set(title='Student test scores', xlabel='Student', ylabel='Score (out of 100)', ylim=(0, 105))
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path(chart), dpi=150)
    plt.close(fig)
    print(f'Average score: {average:.2f}\nChart saved to {chart}')
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True)
    parser.add_argument('--chart', default='assignment1/output/scores.png')
    args = parser.parse_args()
    try:
        run(args.url, args.chart)
    except (ValueError, OSError) as exc:
        parser.exit(1, f'Error: {exc}\n')
