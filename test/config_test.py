from utils.config import Config

# 初始化配置（单例模式，全局只需一次）
config = Config()

# 获取教师默认配置（LLMSettings对象）
print(config)
teacher_config = config.Teacherllm["default"]
print(teacher_config.model)  # 输出: "gpt-4"
print(teacher_config.temperature)  # 输出: 0.7

# 获取特定名称的教师配置
special_teacher = config.Teacherllm["special_teacher"]
print(special_teacher.model)  # 输出: "gpt-4-turbo"

# 学生配置同理
student_config = config.Studentllm["default"]
