"""
MK48.io AI 主程序
"""
import logging
import argparse
import sys
from pathlib import Path

from training.train import MK48Trainer
from env.mk48_env import MK48Env, MK48ImageEnv
from config import LOGGING_CONFIG

# 配置日志
logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG["level"]),
    format=LOGGING_CONFIG["format"],
    handlers=[
        logging.FileHandler(LOGGING_CONFIG["file"]),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def setup_directories():
    """创建必要的目录"""
    from config import DATA_DIR, MODELS_DIR, LOGS_DIR
    
    for dir_path in [DATA_DIR, MODELS_DIR, LOGS_DIR]:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    logger.info("目录结构已创建")


def check_dependencies():
    """检查依赖"""
    try:
        import playwright
        import stable_baselines3
        import torch
        import cv2
        import numpy
        import gymnasium
        
        logger.info("所有依赖已安装")
        return True
        
    except ImportError as e:
        logger.error(f"缺少依赖: {e}")
        logger.info("请运行: pip install -r requirements.txt")
        logger.info("然后运行: playwright install")
        return False


def train_model(args):
    """训练模型"""
    try:
        logger.info("开始训练模式")
        
        # 创建训练器
        trainer = MK48Trainer(env_class=MK48Env)
        
        # 训练
        model = trainer.train(
            total_timesteps=args.timesteps,
            model_path=args.model_path
        )
        
        # 评估
        if args.eval:
            results = trainer.evaluate(
                model,
                num_episodes=args.episodes,
                render=args.render
            )
            logger.info(f"评估结果: {results}")
        
        trainer.close()
        logger.info("训练完成")
        
    except Exception as e:
        logger.error(f"训练失败: {e}")
        sys.exit(1)


def evaluate_model(args):
    """评估模型"""
    try:
        logger.info("开始评估模式")
        
        if not args.model_path:
            logger.error("评估模式需要指定 --model-path")
            sys.exit(1)
        
        # 创建训练器
        trainer = MK48Trainer(env_class=MK48Env)
        
        # 加载模型
        model = trainer.create_model(load_path=args.model_path)
        
        # 评估
        results = trainer.evaluate(
            model,
            num_episodes=args.episodes,
            render=args.render
        )
        
        logger.info(f"评估结果:")
        logger.info(f"  平均奖励: {results['mean_reward']:.2f} ± {results['std_reward']:.2f}")
        logger.info(f"  平均长度: {results['mean_length']:.1f}")
        logger.info(f"  总回合数: {len(results['episode_rewards'])}")
        
        trainer.close()
        logger.info("评估完成")
        
    except Exception as e:
        logger.error(f"评估失败: {e}")
        sys.exit(1)


def demo_mode(args):
    """演示模式"""
    try:
        logger.info("开始演示模式")
        
        # 创建环境
        env = MK48Env(render_mode="human")
        
        # 重置环境
        obs, info = env.reset()
        
        print("演示模式已启动")
        print("按 Ctrl+C 停止")
        print("环境将执行随机动作")
        
        step = 0
        while True:
            # 随机动作
            action = env.action_space.sample()
            
            # 执行动作
            obs, reward, terminated, truncated, info = env.step(action)
            
            # 打印信息
            if step % 10 == 0:
                logger.info(f"步骤 {step}: 奖励={reward:.2f}, 总奖励={info['episode_reward']:.2f}")
            
            # 检查是否结束
            if terminated or truncated:
                logger.info("回合结束，重置环境")
                obs, info = env.reset()
            
            step += 1
            time.sleep(0.1)
        
    except KeyboardInterrupt:
        logger.info("演示停止")
    except Exception as e:
        logger.error(f"演示失败: {e}")
    finally:
        env.close()
        logger.info("演示完成")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="MK48.io AI 自动化系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 训练新模型
  python main.py train --timesteps 100000
  
  # 继续训练
  python main.py train --model-path models/mk48_model_100k.zip --timesteps 50000
  
  # 评估模型
  python main.py eval --model-path models/mk48_model_final.zip --episodes 10 --render
  
  # 演示模式
  python main.py demo
        """
    )
    
    subparsers = parser.add_subparsers(dest="mode", help="运行模式")
    
    # 训练模式
    train_parser = subparsers.add_parser("train", help="训练模型")
    train_parser.add_argument("--timesteps", type=int, default=100000, help="训练步数")
    train_parser.add_argument("--model-path", type=str, help="加载的模型路径")
    train_parser.add_argument("--eval", action="store_true", help="训练后评估")
    train_parser.add_argument("--episodes", type=int, default=5, help="评估回合数")
    train_parser.add_argument("--render", action="store_true", help="渲染评估")
    
    # 评估模式
    eval_parser = subparsers.add_parser("eval", help="评估模型")
    eval_parser.add_argument("--model-path", type=str, required=True, help="模型路径")
    eval_parser.add_argument("--episodes", type=int, default=10, help="评估回合数")
    eval_parser.add_argument("--render", action="store_true", help="渲染")
    
    # 演示模式
    demo_parser = subparsers.add_parser("demo", help="演示模式")
    
    # 检查模式
    check_parser = subparsers.add_parser("check", help="检查环境和依赖")
    
    args = parser.parse_args()
    
    if not args.mode:
        parser.print_help()
        sys.exit(1)
    
    # 设置目录
    setup_directories()
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 执行模式
    if args.mode == "train":
        train_model(args)
    elif args.mode == "eval":
        evaluate_model(args)
    elif args.mode == "demo":
        demo_mode(args)
    elif args.mode == "check":
        logger.info("环境和依赖检查完成")
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()