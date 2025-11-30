"""
LLM推理服务
"""
from typing import Optional, List, Dict, Any
from app.config import settings
from app.utils.logger import logger
from app.utils.exceptions import LLMError


class LLMService:
    """LLM服务类"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self._loaded = False
    
    async def load_model(self):
        """加载LLM模型"""
        if self._loaded:
            return
        
        try:
            if settings.LLM_MODEL_PATH:
                logger.info(f"开始加载LLM模型: {settings.LLM_MODEL_PATH}")
                
                try:
                    # 尝试加载transformers模型
                    from transformers import AutoModelForCausalLM, AutoTokenizer
                    import torch
                    
                    # 检查是否有GPU
                    device = "cuda" if torch.cuda.is_available() else "cpu"
                    logger.info(f"使用设备: {device}")
                    
                    # 加载tokenizer
                    self.tokenizer = AutoTokenizer.from_pretrained(
                        settings.LLM_MODEL_PATH,
                        trust_remote_code=True
                    )
                    
                    # 加载模型
                    self.model = AutoModelForCausalLM.from_pretrained(
                        settings.LLM_MODEL_PATH,
                        trust_remote_code=True,
                        torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                        device_map="auto" if device == "cuda" else None
                    )
                    
                    if device == "cpu":
                        self.model = self.model.to(device)
                    
                    # 设置为评估模式
                    self.model.eval()
                    
                    logger.info("LLM模型加载成功")
                    
                except ImportError:
                    logger.warning("transformers库未安装，使用模拟模式。安装命令: pip install transformers torch")
                    self.model = None
                    self.tokenizer = None
                except Exception as e:
                    logger.warning(f"模型加载失败，将使用模拟模式: {e}")
                    self.model = None
                    self.tokenizer = None
            else:
                logger.warning("未配置LLM模型路径，使用模拟模式")
                self.model = None
                self.tokenizer = None
            
            self._loaded = True
            logger.info("LLM服务初始化完成")
        except Exception as e:
            logger.error(f"LLM服务初始化失败: {e}")
            # 即使失败也标记为已加载，使用模拟模式
            self._loaded = True
            self.model = None
            self.tokenizer = None
    
    async def generate(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None
    ) -> str:
        """
        生成文本
        
        Args:
            prompt: 输入提示词
            max_tokens: 最大token数
            temperature: 温度参数
            top_p: Top-p采样参数
            
        Returns:
            生成的文本
        """
        if not self._loaded:
            await self.load_model()
        
        try:
            # 如果模型未加载，使用模拟模式
            if self.model is None or self.tokenizer is None:
                logger.debug("使用模拟模式生成响应")
                return self._mock_generate(prompt)
            
            # 实际模型推理
            import torch
            
            # 编码输入
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=2048
            )
            
            # 移动到正确的设备
            device = next(self.model.parameters()).device
            inputs = {k: v.to(device) for k, v in inputs.items()}
            
            # 生成响应
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_tokens or settings.LLM_MAX_TOKENS,
                    temperature=temperature or settings.LLM_TEMPERATURE,
                    top_p=top_p or settings.LLM_TOP_P,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # 解码输出（只取新生成的部分）
            input_length = inputs['input_ids'].shape[1]
            generated_tokens = outputs[0][input_length:]
            response = self.tokenizer.decode(generated_tokens, skip_special_tokens=True)
            
            logger.debug(f"LLM生成完成，长度: {len(response)}")
            return response
        except Exception as e:
            logger.error(f"LLM推理失败: {e}")
            raise LLMError(f"推理失败: {str(e)}")
    
    def _mock_generate(self, prompt: str) -> str:
        """
        模拟生成（用于开发测试）
        
        Args:
            prompt: 输入提示词
            
        Returns:
            模拟响应
        """
        # 简单的模拟响应
        if "故障诊断" in prompt or "问题" in prompt:
            return """**根本原因分析：**
根据提供的信息，可能的原因包括：
1. 设备部件磨损或老化
2. 传感器校准偏差
3. 环境因素影响

**建议维护步骤：**
1. 检查相关部件的物理状态
2. 校准传感器
3. 检查环境条件

**所需备件及库存状态：**
- 相关部件：需要检查库存

**紧急程度：**
中

**注意事项：**
建议尽快安排维护，避免影响生产。"""
        else:
            return "这是一个模拟响应。请配置实际的LLM模型以获取真实结果。"
    
    async def generate_stream(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ):
        """
        流式生成文本（生成器）
        
        Args:
            prompt: 输入提示词
            max_tokens: 最大token数
            temperature: 温度参数
            
        Yields:
            生成的文本片段
        """
        # 如果模型未加载，使用模拟流式输出
        if self.model is None or self.tokenizer is None:
            response = await self.generate(prompt, max_tokens, temperature)
            # 模拟流式输出
            words = response.split()
            for word in words:
                yield word + " "
            return
        
        # 实际流式生成
        try:
            import torch
            
            # 编码输入
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=2048
            )
            
            # 移动到正确的设备
            device = next(self.model.parameters()).device
            inputs = {k: v.to(device) for k, v in inputs.items()}
            
            # 流式生成
            with torch.no_grad():
                generated_text = ""
                input_length = inputs['input_ids'].shape[1]
                
                # 使用generate的streamer参数（如果支持）
                # 否则使用逐token生成
                for _ in range(max_tokens or settings.LLM_MAX_TOKENS):
                    outputs = self.model.generate(
                        **inputs,
                        max_new_tokens=1,
                        temperature=temperature or settings.LLM_TEMPERATURE,
                        do_sample=True,
                        pad_token_id=self.tokenizer.eos_token_id
                    )
                    
                    # 获取新生成的token
                    new_token = outputs[0][-1]
                    if new_token == self.tokenizer.eos_token_id:
                        break
                    
                    # 解码新token
                    new_text = self.tokenizer.decode([new_token], skip_special_tokens=True)
                    generated_text += new_text
                    yield new_text
                    
                    # 更新inputs用于下一次迭代
                    inputs['input_ids'] = outputs
                    
        except Exception as e:
            logger.error(f"流式生成失败: {e}")
            # 降级到非流式生成
            response = await self.generate(prompt, max_tokens, temperature)
            words = response.split()
            for word in words:
                yield word + " "


# 全局服务实例
llm_service = LLMService()

