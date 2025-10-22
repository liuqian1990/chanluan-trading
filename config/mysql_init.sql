-- 缠论交易系统数据库初始化脚本

-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS chanluan_trading CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 使用数据库
USE chanluan_trading;

-- 创建用户（如果不存在）
CREATE USER IF NOT EXISTS 'chanluan'@'%' IDENTIFIED BY 'chanluan123';
GRANT ALL PRIVILEGES ON chanluan_trading.* TO 'chanluan'@'%';
FLUSH PRIVILEGES;

-- 创建索引优化
-- 这些索引将在SQLAlchemy创建表后自动创建，这里只是示例

-- K线数据表索引
-- CREATE INDEX idx_klines_symbol_timeframe_timestamp ON klines(symbol, timeframe, timestamp);
-- CREATE INDEX idx_klines_timestamp ON klines(timestamp);

-- 分型数据表索引
-- CREATE INDEX idx_fractals_symbol_timeframe_timestamp ON fractals(symbol, timeframe, timestamp);
-- CREATE INDEX idx_fractals_timestamp ON fractals(timestamp);

-- 笔数据表索引
-- CREATE INDEX idx_strokes_symbol_timeframe_start_time ON strokes(symbol, timeframe, start_time);
-- CREATE INDEX idx_strokes_level ON strokes(level);

-- 线段数据表索引
-- CREATE INDEX idx_segments_symbol_timeframe_start_time ON segments(symbol, timeframe, start_time);
-- CREATE INDEX idx_segments_level ON segments(level);

-- 中枢数据表索引
-- CREATE INDEX idx_centers_symbol_timeframe_start_time ON centers(symbol, timeframe, start_time);
-- CREATE INDEX idx_centers_level ON centers(level);

-- 交易信号表索引
-- CREATE INDEX idx_signals_symbol_timestamp ON trading_signals(symbol, timestamp);
-- CREATE INDEX idx_signals_timestamp ON trading_signals(timestamp);

-- 设置MySQL配置优化
SET GLOBAL innodb_buffer_pool_size = 256M;
SET GLOBAL max_connections = 200;
SET GLOBAL query_cache_size = 32M;
SET GLOBAL query_cache_type = 1;
SET GLOBAL slow_query_log = 1;
SET GLOBAL long_query_time = 2;
