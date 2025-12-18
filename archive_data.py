import os
import tarfile
import time
from datetime import datetime
import glob

# 配置参数
DATA_DIR = 'data'  # 要归档的目录
ARCHIVE_DIR = 'archives'  # 归档文件存放目录
MAX_ARCHIVES = 10  # 最大保留的归档文件数量

def ensure_dir_exists(directory):
    """确保目录存在"""
    if not os.path.exists(directory):
        os.makedirs(directory)

def create_archive():
    """创建归档文件"""
    ensure_dir_exists(ARCHIVE_DIR)
    
    # 生成带日期的文件名
    today = datetime.now().strftime('%Y-%m-%d')
    archive_name = f'data_backup_{today}.tar.gz'
    archive_path = os.path.join(ARCHIVE_DIR, archive_name)
    
    # 创建tar.gz文件
    with tarfile.open(archive_path, 'w:gz') as tar:
        tar.add(DATA_DIR, arcname=os.path.basename(DATA_DIR))
    
    print(f"已创建归档: {archive_path}")
    return archive_path

def cleanup_old_archives():
    """清理旧的归档文件，只保留最新的MAX_ARCHIVES个"""
    archives = glob.glob(os.path.join(ARCHIVE_DIR, 'data_backup_*.tar.gz'))
    
    # 按修改时间排序，最新的在前面
    archives.sort(key=os.path.getmtime, reverse=True)
    
    # 删除超出数量的旧归档
    if len(archives) > MAX_ARCHIVES:
        for old_archive in archives[MAX_ARCHIVES:]:
            os.remove(old_archive)
            print(f"已删除旧归档: {old_archive}")

def main_loop():
    """主循环，每天执行一次归档"""
    print("归档脚本已启动，按Ctrl+C终止...")
    
    # 第一次启动时立即归档
    print("首次运行，立即执行归档...")
    create_archive()
    cleanup_old_archives()
    
    while True:
        try:
            # 计算到明天同一时间的秒数
            now = datetime.now()
            tomorrow = now.replace(day=now.day+1, hour=0, minute=0, second=0, microsecond=0)
            wait_seconds = (tomorrow - now).total_seconds()
            
            print(f"下一次归档将在 {tomorrow} 进行")
            time.sleep(wait_seconds)
            
            # 执行归档和清理
            create_archive()
            cleanup_old_archives()
            
        except KeyboardInterrupt:
            print("\n脚本被用户终止")
            break
        except Exception as e:
            print(f"发生错误: {e}")
            # 出错后等待一小时再重试
            time.sleep(3600)

if __name__ == '__main__':
    ensure_dir_exists(DATA_DIR)
    ensure_dir_exists(ARCHIVE_DIR)
    main_loop()