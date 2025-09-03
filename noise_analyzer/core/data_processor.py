import pandas as pd

class DataProcessor:
    """Handles advanced processing and sampling of noise data."""
    def __init__(self, max_points=5000):
        self.max_points = max_points

    def get_numeric_columns(self, df: pd.DataFrame) -> list:
        """Identifies numeric columns in the DataFrame, excluding time."""
        numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
        return [col for col in numeric_cols if 'time' not in col.lower()]

    def process_large_dataset(self, df: pd.DataFrame) -> pd.DataFrame:
        """Samples a large DataFrame to prevent UI lag, preserving key data points."""
        if len(df) <= self.max_points:
            return df

        # 1. Basic step-based sampling to get a baseline
        step = len(df) // self.max_points
        sampled_df = df.iloc[::step].copy()

        # 2. Find and add global min/max points for each metric to ensure they are not missed
        numeric_cols = self.get_numeric_columns(df)
        indices_to_add = set()

        for col in numeric_cols:
            # Convert column to numeric, coercing errors, then drop NaNs for idxmax/idxmin
            numeric_series = pd.to_numeric(df[col], errors='coerce').dropna()
            if not numeric_series.empty:
                max_idx = numeric_series.idxmax()
                min_idx = numeric_series.idxmin()
                indices_to_add.add(max_idx)
                indices_to_add.add(min_idx)

        # 3. Add the identified min/max indices to the sampled DataFrame
        # Use a set difference to avoid adding indices that are already present
        new_indices = list(indices_to_add - set(sampled_df.index))
        if new_indices:
            additional_points = df.loc[new_indices]
            sampled_df = pd.concat([sampled_df, additional_points])
        
        # 4. Sort the final DataFrame by index to maintain chronological order
        return sampled_df.sort_index()

    def calculate_statistics(self, df: pd.DataFrame, metrics: list) -> dict:
        """Calculates a set of statistics for the given metrics."""
        stats = {}
        for metric in metrics:
            # Find the actual column name in the DataFrame
            col_candidates = [c for c in df.columns if metric in c]
            if not col_candidates:
                continue
            col = col_candidates[0]
            
            data = pd.to_numeric(df[col], errors='coerce').dropna()
            if not data.empty:
                stats[metric] = {
                    'mean': round(data.mean(), 2),
                    'median': round(data.median(), 2),
                    'std': round(data.std(), 2),
                    'min': round(data.min(), 2),
                    'max': round(data.max(), 2),
                    'percentile_90': round(data.quantile(0.9), 2),
                    'percentile_95': round(data.quantile(0.95), 2),
                    'exceedance_85db': len(data[data > 85])
                }
        return stats

    def detect_noise_events(self, df: pd.DataFrame, threshold_db=10, window_size=10) -> list:
        """Detects unusual noise events where a value spikes above its rolling average."""
        events = []
        event_metrics = ['Lmax(Main)', 'Lpeak(Main)']

        for metric in event_metrics:
            col_candidates = [c for c in df.columns if metric in c]
            if not col_candidates:
                continue
            col = col_candidates[0]

            data_series = pd.to_numeric(df[col], errors='coerce').dropna()
            if data_series.empty:
                continue

            # Calculate rolling mean and identify spikes
            rolling_mean = data_series.rolling(window=window_size, center=True).mean()
            # Fill NaNs at the edges of the rolling mean
            rolling_mean.fillna(method='bfill', inplace=True)
            rolling_mean.fillna(method='ffill', inplace=True)

            spikes = data_series[data_series > rolling_mean + threshold_db]

            for idx, value in spikes.items():
                events.append({
                    'time': df.loc[idx, 'Start Time'],
                    'metric': metric,
                    'value': round(value, 2),
                    'severity': 'high' if value > 100 else 'medium'
                })
        
        # Sort events by time
        return sorted(events, key=lambda x: x['time'])
