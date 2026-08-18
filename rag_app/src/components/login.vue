<template>
  <div class="login-container">
    <el-card class="login-card">
      <!-- 卡片头部 -->
      <template #header>
        <div class="card-header">
          <h1>
            <el-icon>
              <User/>
            </el-icon>
            Login
          </h1>
          <p>{{ isPasswordLogin ? '请输入用户名和密码登录' : '请输入邮箱号并完成验证码验证' }}</p>
          <!-- 切换登录方式按钮放在头部下方 -->
          <el-button link @click="isPasswordLogin = !isPasswordLogin" style="margin-top: 8px;">
            {{ isPasswordLogin ? '切换验证码登录' : '切换密码登录' }}
          </el-button>
        </div>
      </template>

      <!-- 登录表单 -->
      <el-form class="login-form">
        <!-- 账号输入：根据模式切换 邮箱/用户名 -->
        <el-form-item>
          <el-input
              v-model="email_username"

              :placeholder="isPasswordLogin ? '请输入用户名' : '请输入邮箱'"
              :disabled="!isCode && !isPasswordLogin"
          >
            <template #prefix>
              <el-icon>
                <Message/>
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <!-- 验证码输入 (仅在验证码模式下显示) -->
        <el-form-item v-if="!isPasswordLogin">
          <el-input
              v-model="code"
              :disabled="isCode"
              placeholder="请输入验证码"
          >
            <template #prefix>
              <el-icon>
                <Key/>
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <!-- 密码输入 (仅在密码模式下显示) -->
        <el-form-item v-if="isPasswordLogin">
          <el-input
              v-model="password"
              type="password"
              show-password
              placeholder="请输入密码"
          >
            <template #prefix>
              <el-icon>
                <Key/>
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <!-- 发送验证码按钮 -->
        <el-button
            v-if="!isPasswordLogin"
            type="primary"
            size="large"
            class="submit-btn"
            @click="sendEmail"
            v-show="isCode"
        >
          发送验证码
        </el-button>

        <!-- 验证码登录按钮 -->
        <el-button
            v-if="!isPasswordLogin"
            type="success"
            size="large"
            class="submit-btn"
            @click="checkCode"
            v-show="!isCode"
        >
          登录
        </el-button>

        <!-- 密码登录按钮 -->
        <el-button
            v-if="isPasswordLogin"
            type="success"
            size="large"
            class="submit-btn"
            @click="passwordLogin"
        >
          登录
        </el-button>

        <!-- 注册按钮 -->
        <el-button
            link
            class="register-btn"
            @click="goToRegisterPage">
          没有账号？去注册
        </el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
//getCurrentInstance()：获取当前组件实例对象的函数
import {ref, getCurrentInstance} from "vue";
import {ElMessage} from "element-plus";
import {Message, Key, User} from "@element-plus/icons-vue";
import {onMounted, onUnmounted} from 'vue'


//定义控制输入框是否禁用和点击事件显隐的变量【默认启用】
let isCode = ref(true)
let isPasswordLogin = ref(false)

//定义保存邮箱号和验证码变量【默认值都为空】
let email_username = ref('')
let username = ref('')
let password = ref('')
let code = ref('')
//定义当前组件实例对象【用于获取当前组件实例对象】
let proxy = getCurrentInstance().proxy//需要通过这个对象才可以访问到main.js中定义的$axios变量

//挂载函数
onMounted(() => {
  //在组件挂载时执行的代码
  username.value = sessionStorage.getItem("username");
});

//定义发送验证码的函数
function sendEmail() {
  ElMessage.info("发送验证码")
  //获取用户输入的邮箱号
  console.log(email_username.value)
  let sendEmail = email_username.value
  //通过封装的axios请求访问服务器stu_fastapi中定义的发送验证码的接口sendEmail，发送邮箱号给服务器
  proxy.$axios({
    //请求地址
    url: 'users/sendEmail',//请求地址，服务器请求路径
    //请求方式
    method: 'get',
    //请求参数
    params: {
      email: sendEmail//请求参数的key必须和接口中定义的形参名一致
    },
  }).then(res => { //请求成功后的回调函数
    //获取服务器返回的响应码、响应信息、响应数据
    let code = res.data.code;
    let msg = res.data.message;
    let data = res.data.data;//data内容就是当前用户名【将它存起来，用于其他页面取值使用】
    //逻辑判断【判断响应码是否为200成功响应】
    if (code === 200) {//这里使用===进行严格判断【不仅值要相等，数据类型也要相等——全等】，因为code是数字类型，msg是字符串类型
      //响应成功于是改变isCode变量的值【实现“发送验证码”隐藏，“验证验证码”显示，邮箱号输入框被禁用】
      isCode.value = !isCode.value
      //响应成功后把用户名信息存储到sessionStorage中---setItem(key,value)
      sessionStorage.setItem('username', data)
      ElMessage.success(msg);
    }
  });
}

//定义验证验证码的函数
function checkCode() {
  //将输入的邮箱号和验证码封装成一个对象，用来传递给服务器
  let checkCode = {//类似于python中的字典
    email: email_username.value,
    code: code.value
    //注意：这里两个值必须与接口中定义的形参名一致
  }
  //将封装好的对象转换成服务器中checkCode接口中的json数据格式【后端接口在FastAPI框架下会自动转换成JSON格式传回给前端】
  // JSON.stringify(checkCode) --- 把checkCode js对象转为json
  // JSON.parse(json) --- 把json转为js对象
  // axios中使用post请求，设置参数的时候用data属性，比如 data: JSON.stringify(checkCode)
  JSON.stringify(checkCode)
  //通过封装的axios请求访问服务器stu_fastapi中定义的验证验证码的接口checkCode，发送checkCode对象给服务器
  proxy.$axios({
    //请求地址
    url: 'users/checkCode',
    //请求方式
    method: 'post',
    //请求参数
    data: JSON.stringify(checkCode),//请求参数的key必须和接口中定义的形参名一致
  }).then(res => { //请求成功后的回调函数
    //获取服务器返回的响应码、响应信息
    let code = res.data.code;
    let msg = res.data.message;
    let data = res.data.data;
    //逻辑判断【判断响应码是否为200成功响应】
    if (code === 200) {
      //响应成功于是弹出提示框【内容为响应信息】
      //弹出提示框【内容为响应信息】
      ElMessage.success("登录成功！");
      //登陆成功，保存返回的token
      localStorage.setItem('token', data['token'])
      //登录成功，保存返回的nickname
      localStorage.setItem('displayNickname', data['nickname'])
      //延迟函数【延迟跳转界面】---setTimeout(function,time)---延迟time毫秒执行function
      setTimeout(() => {
        //跳转到聊天页面
        router.push('/chat');
      }, 1000)
    } else {
      //响应失败于是弹出提示框
      ElMessage.error(msg);
    }
  });
}

//密码登录函数
function passwordLogin() {
  //强制将用户名和密码转换成字符串类型
  console.log('准备发送的数据:', {
    username: email_username.value,
    password: password.value,
  });
  proxy.$axios({
    url: 'users/passwordLogin',
    method: 'post',
    data: {
      username: email_username.value,
      password: password.value,
    }
  }).then(res => {
    let code = res.data.code;
    let msg = res.data.message;
    let data = res.data.data;
    if (code === 200) {
      ElMessage.success("登录成功！");
      //登陆成功，保存返回的token
      localStorage.setItem('token', data['token'])
      //响应成功后把用户名信息存储到sessionStorage中---setItem(key,value)
      sessionStorage.setItem('username', data['username'])
      //把用户的昵称信息也保存在localStorage中方便后续chat页面全局显示nickname的变动
      localStorage.setItem('displayNickname', data['nickname'])
      setTimeout(() => {
        router.push('/chat');
      }, 1000)
    } else {
      ElMessage.error(msg);
    }
  }).catch(err => {
    console.error("登录失败详情:", err.response?.data);
  });
}


//补充：跳转页面的实现
import {useRouter} from 'vue-router'
//创建路由对象
const router = useRouter()

//定义跳转注册页面函数
function goToRegisterPage() {
  //跳转到注册页面
  router.push('/register')

}

</script>

<!--利用AI丰富页面-->
<style scoped>
/* 页面整体 */
.login-container {
  width: 100%;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  /* 改为浅灰到中灰的渐变，清爽明亮 */
  background: linear-gradient(135deg, #f5f5f5, #e0e0e0);
}

/* 登录卡片 */
.login-card {
  width: 420px;
  border-radius: 18px;
  padding: 10px;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
  transition: 0.3s;
}

/* 鼠标悬停 */
.login-card:hover {
  transform: translateY(-8px);
}

/* 标题区域 */
.card-header {
  text-align: center;
}

.card-header h1 {
  font-size: 32px;
  font-weight: 700;
  color: #333;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
}

.card-header p {
  margin-top: 10px;
  color: #888;
  font-size: 14px;
}

/* 表单 */
.login-form {
  padding: 10px 20px 20px;
}

/* 表单label */
/* 核心对齐调整：固定标签宽度，实现右对齐 */
:deep(.el-form-item__label) {
  font-weight: 600;
  color: #555;
  width: 80px !important; /* 固定标签宽度，确保“用户名”和“密码”右侧对齐 */
  text-align: right !important; /* 标签文字右对齐，与输入框之间自然留出间距 */
  padding-right: 20px; /* 标签与输入框之间的间距 */
}

/* 输入框 */
:deep(.el-input) {
  height: 45px;
}

:deep(.el-input__wrapper) {
  border-radius: 10px;
}


/* 登录按钮 - 改为深灰色系 */
.submit-btn {
  width: 100%;
  height: 45px;
  margin-top: 10px;
  border-radius: 10px;
  font-size: 16px;
  font-weight: 600;
  background: #333333;
  border: none;
  color: #fff;
  transition: all 0.3s ease;
}

.submit-btn:hover {
  background: #555555;
}

/* 注册按钮 - 改为深灰色文字 */
.register-btn {
  width: 100%;
  margin-top: 15px;
  color: #555555;
  transition: all 0.3s ease;
}

.register-btn:hover {
  color: #000000;
}

/* 响应式 */
@media (max-width: 600px) {
  .login-card {
    width: 90%;
  }
}
</style>




