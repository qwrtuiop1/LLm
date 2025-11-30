"""
MinIO对象存储服务
"""
from typing import Optional, BinaryIO
from minio import Minio
from minio.error import S3Error
from app.config import settings
from app.utils.logger import logger
from app.utils.exceptions import PVDiagnosisException


class MinIOService:
    """MinIO服务类"""
    
    def __init__(self):
        self.client = None
        self._connected = False
    
    def connect(self):
        """连接MinIO"""
        try:
            self.client = Minio(
                settings.MINIO_ENDPOINT,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=settings.MINIO_SECURE
            )
            # 确保bucket存在
            if not self.client.bucket_exists(settings.MINIO_BUCKET_NAME):
                self.client.make_bucket(settings.MINIO_BUCKET_NAME)
            self._connected = True
            logger.info("MinIO连接成功")
        except Exception as e:
            logger.error(f"MinIO连接失败: {e}")
            raise PVDiagnosisException(f"连接MinIO失败: {str(e)}")
    
    def upload_file(
        self,
        object_name: str,
        file_data: BinaryIO,
        content_type: Optional[str] = None
    ) -> str:
        """
        上传文件
        
        Args:
            object_name: 对象名称（文件路径）
            file_data: 文件数据（二进制流）
            content_type: 内容类型
            
        Returns:
            对象URL
        """
        if not self._connected:
            self.connect()
        
        try:
            self.client.put_object(
                settings.MINIO_BUCKET_NAME,
                object_name,
                file_data,
                length=-1,
                part_size=10*1024*1024,
                content_type=content_type
            )
            logger.info(f"文件上传成功: {object_name}")
            return f"{settings.MINIO_ENDPOINT}/{settings.MINIO_BUCKET_NAME}/{object_name}"
        except S3Error as e:
            logger.error(f"MinIO上传失败: {e}")
            raise PVDiagnosisException(f"上传文件失败: {str(e)}")
    
    def download_file(self, object_name: str) -> bytes:
        """
        下载文件
        
        Args:
            object_name: 对象名称
            
        Returns:
            文件数据（字节）
        """
        if not self._connected:
            self.connect()
        
        try:
            response = self.client.get_object(
                settings.MINIO_BUCKET_NAME,
                object_name
            )
            data = response.read()
            response.close()
            response.release_conn()
            return data
        except S3Error as e:
            logger.error(f"MinIO下载失败: {e}")
            raise PVDiagnosisException(f"下载文件失败: {str(e)}")
    
    def delete_file(self, object_name: str) -> bool:
        """
        删除文件
        
        Args:
            object_name: 对象名称
            
        Returns:
            是否删除成功
        """
        if not self._connected:
            self.connect()
        
        try:
            self.client.remove_object(
                settings.MINIO_BUCKET_NAME,
                object_name
            )
            logger.info(f"文件删除成功: {object_name}")
            return True
        except S3Error as e:
            logger.error(f"MinIO删除失败: {e}")
            raise PVDiagnosisException(f"删除文件失败: {str(e)}")


# 全局服务实例
minio_service = MinIOService()

