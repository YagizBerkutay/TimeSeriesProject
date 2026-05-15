import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import adfuller
from scipy import stats
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from sklearn.decomposition import PCA
from sklearn.feature_selection import SelectKBest, f_regression
import warnings
warnings.filterwarnings('ignore')

class DataPreprocessor:
    """Veri ön işleme işlemlerini gerçekleştiren sınıf"""
    
    def __init__(self):
        self.preprocessing_steps = []
        self.scalers = {}
        self.feature_importance = {}
        
    def detect_outliers(self, data, method='iqr'):
        """Aykırı değerleri tespit eder"""
        if method == 'iqr':
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            outliers = (data < lower_bound) | (data > upper_bound)
        elif method == 'zscore':
            z_scores = np.abs(stats.zscore(data.dropna()))
            outliers = z_scores > 3
        return outliers
    
    def handle_outliers(self, data, method='remove'):
        """Aykırı değerleri işler"""
        outliers = self.detect_outliers(data)
        if method == 'remove':
            return data[~outliers]
        elif method == 'cap':
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            data_capped = data.copy()
            data_capped[data_capped < lower_bound] = lower_bound
            data_capped[data_capped > upper_bound] = upper_bound
            return data_capped
        return data
    
    def check_stationarity(self, data):
        """Zaman serisinin durağanlığını kontrol eder"""
        result = adfuller(data.dropna())
        return {
            'adf_statistic': result[0],
            'p_value': result[1],
            'critical_values': result[4],
            'is_stationary': result[1] < 0.05
        }
    
    def handle_missing_data(self, df, method='ffill_bfill', limit=None):
        """Eksik verileri işler"""
        df_cleaned = df.copy()
        numeric_cols = df_cleaned.select_dtypes(include=np.number).columns
        initial_null_count = df_cleaned.loc[:, numeric_cols].isnull().sum().sum()
        
        if method == 'ffill_bfill':
            df_cleaned.loc[:, numeric_cols] = df_cleaned.loc[:, numeric_cols].ffill().bfill()
        elif method == 'interpolate':
            df_cleaned.loc[:, numeric_cols] = df_cleaned.loc[:, numeric_cols].interpolate(method='linear')
        elif method == 'mean':
            for col in numeric_cols:
                df_cleaned[col].fillna(df_cleaned[col].mean(), inplace=True)
        
        final_null_count = df_cleaned.loc[:, numeric_cols].isnull().sum().sum()
        print(f"\nEksik veriler işleniyor... (Başlangıç: {initial_null_count}, Sonuç: {final_null_count})")
        return df_cleaned
    
    def prepare_data(self, file_path, timestamp_label):
        """Veriyi hazırlar ve yükler"""
        try:
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path, index_col=timestamp_label, parse_dates=True)
            elif file_path.endswith('.xlsx'):
                df = pd.read_excel(file_path, index_col=timestamp_label, parse_dates=True)
            else:
                raise ValueError("Desteklenmeyen dosya formatı. Lütfen CSV veya Excel dosyası seçin.")
                
            if not isinstance(df.index, pd.DatetimeIndex):
                df.index = pd.to_datetime(df.index, errors='coerce')
                
            return df
        except FileNotFoundError:
            raise FileNotFoundError(f"Belirtilen dosya yolu bulunamadı: {file_path}")
        except Exception as e:
            raise Exception(f"Veri okuma sırasında bir hata oluştu: {e}")
    
    def detect_categorical_column(self, df, keywords):
        """Kategorik sütun tespit eder"""
        for col in df.columns:
            if any(keyword.lower() in col.lower() for keyword in keywords):
                return col
        return None
    
    def process_categorical_data(self, df, categorical_column, target_label, frequency):
        """Kategorik veriyi işler"""
        df_list = []
        unique_categories = df[categorical_column].unique()
        
        for cat in unique_categories:
            cat_df = df[df[categorical_column] == cat].copy()
            cat_df.loc[cat_df[target_label] == 0, target_label] = np.nan
            cat_df_resampled = cat_df.resample(frequency).sum()
            cat_df_cleaned = self.handle_missing_data(cat_df_resampled)
            cat_df_cleaned[categorical_column] = cat
            df_list.append(cat_df_cleaned)
        
        return pd.concat(df_list)
    
    def process_single_column_data(self, df, target_label, frequency):
        """Tek sütunlu veriyi işler"""
        df_processed = df.copy()
        df_processed.loc[df_processed[target_label] == 0, target_label] = np.nan
        df_resampled = df_processed.resample(frequency).sum()
        return self.handle_missing_data(df_resampled)
    
    def scale_features(self, df, method='standard', columns=None):
        """Özellikleri ölçeklendirir"""
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns
        
        df_scaled = df.copy()
        
        if method == 'standard':
            scaler = StandardScaler()
        elif method == 'minmax':
            scaler = MinMaxScaler()
        elif method == 'robust':
            scaler = RobustScaler()
        else:
            raise ValueError("Geçersiz ölçeklendirme yöntemi")
        
        df_scaled[columns] = scaler.fit_transform(df[columns])
        self.scalers[method] = scaler
        self.preprocessing_steps.append(f"Feature scaling: {method}")
        
        return df_scaled
    
    def create_lag_features(self, df, target_column, lags=[1, 7, 30]):
        """Gecikme özellikleri oluşturur"""
        df_lagged = df.copy()
        
        for lag in lags:
            df_lagged[f'{target_column}_lag_{lag}'] = df[target_column].shift(lag)
        
        self.preprocessing_steps.append(f"Lag features created: {lags}")
        return df_lagged
    
    def create_rolling_features(self, df, target_column, windows=[7, 14, 30]):
        """Hareketli ortalama özellikleri oluşturur"""
        df_rolling = df.copy()
        
        for window in windows:
            df_rolling[f'{target_column}_rolling_mean_{window}'] = df[target_column].rolling(window=window).mean()
            df_rolling[f'{target_column}_rolling_std_{window}'] = df[target_column].rolling(window=window).std()
            df_rolling[f'{target_column}_rolling_min_{window}'] = df[target_column].rolling(window=window).min()
            df_rolling[f'{target_column}_rolling_max_{window}'] = df[target_column].rolling(window=window).max()
        
        self.preprocessing_steps.append(f"Rolling features created: {windows}")
        return df_rolling
    
    def create_seasonal_features(self, df):
        """Mevsimsel özellikler oluşturur"""
        df_seasonal = df.copy()
        
        if isinstance(df.index, pd.DatetimeIndex):
            df_seasonal['year'] = df.index.year
            df_seasonal['month'] = df.index.month
            df_seasonal['day'] = df.index.day
            df_seasonal['day_of_week'] = df.index.dayofweek
            df_seasonal['quarter'] = df.index.quarter
            df_seasonal['is_weekend'] = df.index.dayofweek.isin([5, 6]).astype(int)
        
        self.preprocessing_steps.append("Seasonal features created")
        return df_seasonal
    
    def remove_duplicates(self, df):
        """Tekrarlanan satırları kaldırır"""
        initial_rows = len(df)
        df_cleaned = df.drop_duplicates()
        removed_rows = initial_rows - len(df_cleaned)
        
        if removed_rows > 0:
            self.preprocessing_steps.append(f"Removed {removed_rows} duplicate rows")
        
        return df_cleaned
    
    def handle_infinite_values(self, df, method='replace'):
        """Sonsuz değerleri işler"""
        df_cleaned = df.copy()
        numeric_cols = df_cleaned.select_dtypes(include=[np.number]).columns
        
        if method == 'replace':
            df_cleaned[numeric_cols] = df_cleaned[numeric_cols].replace([np.inf, -np.inf], np.nan)
        elif method == 'remove':
            df_cleaned = df_cleaned.replace([np.inf, -np.inf], np.nan)
            df_cleaned = df_cleaned.dropna()
        
        self.preprocessing_steps.append(f"Infinite values handled: {method}")
        return df_cleaned
    
    def normalize_data(self, df, method='zscore'):
        """Veriyi normalize eder"""
        df_normalized = df.copy()
        numeric_cols = df_normalized.select_dtypes(include=[np.number]).columns
        
        if method == 'zscore':
            df_normalized[numeric_cols] = (df_normalized[numeric_cols] - df_normalized[numeric_cols].mean()) / df_normalized[numeric_cols].std()
        elif method == 'minmax':
            df_normalized[numeric_cols] = (df_normalized[numeric_cols] - df_normalized[numeric_cols].min()) / (df_normalized[numeric_cols].max() - df_normalized[numeric_cols].min())
        
        self.preprocessing_steps.append(f"Data normalized: {method}")
        return df_normalized
    
    def feature_selection(self, df, target_column, k=10):
        """Özellik seçimi yapar"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        feature_cols = [col for col in numeric_cols if col != target_column]
        
        if len(feature_cols) > k:
            selector = SelectKBest(score_func=f_regression, k=k)
            X = df[feature_cols].fillna(0)
            y = df[target_column].fillna(0)
            
            selector.fit(X, y)
            selected_features = X.columns[selector.get_support()].tolist()
            
            self.feature_importance = dict(zip(feature_cols, selector.scores_))
            self.preprocessing_steps.append(f"Feature selection: {k} features selected")
            
            return df[selected_features + [target_column]]
        
        return df
    
    def detect_and_handle_skewness(self, df, threshold=1.0):
        """Çarpıklık tespit eder ve düzeltir"""
        df_skewed = df.copy()
        numeric_cols = df_skewed.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            skewness = df_skewed[col].skew()
            if abs(skewness) > threshold:
                if skewness > 0:
                    df_skewed[col] = np.log1p(df_skewed[col] - df_skewed[col].min() + 1)
                else:
                    df_skewed[col] = np.sqrt(df_skewed[col] - df_skewed[col].min())
        
        self.preprocessing_steps.append(f"Skewness correction applied (threshold: {threshold})")
        return df_skewed
    
    def create_interaction_features(self, df, target_column):
        """Etkileşim özellikleri oluşturur"""
        df_interaction = df.copy()
        numeric_cols = df_interaction.select_dtypes(include=[np.number]).columns
        feature_cols = [col for col in numeric_cols if col != target_column]
        
        if len(feature_cols) >= 2:
            for i in range(len(feature_cols)):
                for j in range(i+1, len(feature_cols)):
                    col1, col2 = feature_cols[i], feature_cols[j]
                    df_interaction[f'{col1}_x_{col2}'] = df_interaction[col1] * df_interaction[col2]
        
        self.preprocessing_steps.append("Interaction features created")
        return df_interaction
    
    def get_preprocessing_summary(self):
        """Ön işleme adımlarının özetini döndürür"""
        return {
            'steps': self.preprocessing_steps,
            'scalers': list(self.scalers.keys()),
            'feature_importance': self.feature_importance
        }
    
    def reset_preprocessing(self):
        """Ön işleme durumunu sıfırlar"""
        self.preprocessing_steps = []
        self.scalers = {}
        self.feature_importance = {} 