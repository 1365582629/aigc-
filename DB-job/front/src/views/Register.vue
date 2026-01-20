<template>
  <div class="home-background">
    <div class="auth-container">
      <h2 class="title">注册</h2>
      <el-form :model="form" ref="form" label-width="80px" @submit.prevent="handleRegister" :rules="rules">
        <!-- 用户名 -->
        <el-form-item label="用户名" prop="user_name">
          <el-input
            v-model="form.user_name"
            placeholder="请输入用户名"
            clearable
            autocomplete="new-password"
          />
        </el-form-item>

        <!-- 密码 -->
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            clearable
            autocomplete="new-password"
          />
        </el-form-item>

        <!-- 确认密码 -->
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="form.confirmPassword"
            type="password"
            placeholder="确认密码"
            clearable
            autocomplete="new-password"
          />
        </el-form-item>

        <!-- 注册按钮 -->
        <el-form-item>
          <el-button type="primary" size="large" style="width: 100%;" @click="handleRegister">注册</el-button>
        </el-form-item>

        <!-- 登录链接 -->
        <div class="login-link">
          <span>已有账号？</span>
          <router-link to="/login">登录</router-link>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script>
import axios from 'axios';
import { ElMessage } from 'element-plus';

export default {
  data() {
    return {
      form: {
        user_name: '',
        password: '',
        confirmPassword: '',
      },
      // 定义表单的验证规则
      rules: {
        user_name: [
          { required: true, message: '用户名不能为空', trigger: 'blur' },
        ],
        password: [
          { required: true, message: '密码不能为空', trigger: 'blur' },
        ],
        confirmPassword: [
          { required: true, message: '确认密码不能为空', trigger: 'blur' },
        ],
      },
    };
  },
  methods: {
    async handleRegister() {
      // 手动触发验证，验证表单
      this.$refs.form.validate(async (valid) => {
        if (valid) {
          // 检查密码是否一致
          if (this.form.password !== this.form.confirmPassword) {
            ElMessage.error('密码不一致');
            return;
          }

          try {
            const response = await axios.post('http://10.180.85.112:5000/auth/register', {
              user_name: this.form.user_name,
              password: this.form.password,
            });

            if (response.data.success) {
              ElMessage.success('注册成功');
              this.$router.push('/login');  // 注册成功，跳转到登录页面
            } else {
              ElMessage.error('注册失败');
            }
          } catch (error) {
            console.error('注册失败', error);
            ElMessage.error('注册失败，请稍后再试');
          }
        } else {
          ElMessage.error('请填写完整的表单');
        }
      });
    },
  },
};
</script>

<style scoped>
.home-background {
  width: 100%;
  height: 100vh;
  background-image: url('../images/background2.png'); /* 设置背景图片 */
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  display: flex;
  justify-content: center;
  align-items: center;
}

.auth-container {
  max-width: 600px;
  width: 80%;
  padding: 60px;
  border: 1px solid #ddd;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
  background-color: #fff;
  position: relative;
}

.title {
  text-align: center;
  margin-bottom: 40px;
  font-size: 32px;
  color: #333;
}

.el-form-item {
  margin-bottom: 30px;
}

.login-link {
  text-align: center;
  margin-top: 30px;
  font-size: 16px;
}

.login-link a {
  color: #409EFF;
}
</style>
