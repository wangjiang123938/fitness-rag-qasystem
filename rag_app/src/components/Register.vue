<template>

  <div class="register-container">


    <el-card class="register-card">


      <!-- 标题区域 -->

      <template #header>

        <div class="card-header">


          <h1>

            <el-icon>

              <User/>

            </el-icon>


            Sign up


          </h1>


          <p>

            请创建账号和密码并完成邮箱验证


          </p>


        </div>


      </template>


      <!-- 注册表单 -->

      <el-form class="register-form">


        <!-- 用户名 -->

        <el-form-item>


          <el-input

              v-model="username"

              :disabled="!isCode"

              placeholder="请输入用户名">


            <template #prefix>


              <el-icon>

                <User/>

              </el-icon>


            </template>


          </el-input>


        </el-form-item>


        <!-- 邮箱 -->


        <el-form-item>


          <el-input

              v-model="email"

              :disabled="!isCode"

              placeholder="请输入邮箱">


            <template #prefix>


              <el-icon>

                <Message/>

              </el-icon>


            </template>


          </el-input>


        </el-form-item>
        <!-- 密码 -->


        <el-form-item>


          <el-input
              v-model="password"
              :disabled="!isCode"
              type="password"
              show-password
              placeholder="请输入密码">


            <template #prefix>


              <el-icon>

                <Lock/>

              </el-icon>


            </template>


          </el-input>


        </el-form-item>


        <!-- 验证码 -->


        <el-form-item>


          <el-input


              v-model="code"

              :disabled="isCode"

              placeholder="请输入验证码">


            <template #prefix>


              <el-icon>

                <Key/>

              </el-icon>


            </template>


          </el-input>


        </el-form-item>


        <!-- 发送验证码 -->

        <el-button


            type="primary"

            size="large"

            class="submit-btn"

            @click="sendEmail"

            v-show="isCode">


          发送验证码


        </el-button>


        <!-- 注册 -->

        <el-button


            type="success"

            size="large"

            class="submit-btn"

            @click="checkCode"

            v-show="!isCode">


          注册


        </el-button>


        <!-- 返回登录 -->


        <el-button


            link

            class="back-btn"

            @click="goBack">


          已有账号？返回登录


        </el-button>


      </el-form>


    </el-card>


  </div>


</template>


<script setup>
//引入路由对象【实现跳转页面】
import {useRouter} from 'vue-router'
//创建路由对象
const router = useRouter()
//getCurrentInstance()：获取当前组件实例对象的函数
import {ref, getCurrentInstance} from "vue";
import {ElMessage} from "element-plus";
import {Message, Key, User, Lock} from "@element-plus/icons-vue";

//定义控制输入框是否禁用和点击事件显隐的变量【默认启用】
let isCode = ref(true)
//定义保存用户名、邮箱号、密码和验证码变量【默认值都为空】
let username = ref('')
let email = ref('')
let password = ref('')
let code = ref('')
//定义当前组件实例对象【用于获取当前组件实例对象】
let proxy = getCurrentInstance().proxy//需要通过这个对象才可以访问到main.js中定义的$axios变量

//定义发送验证码的函数
function sendEmail() {
  //获取用户输入用户名和邮箱号和密码打包成一个对象，用来传递给服务器
  let register = {
    email: email.value,
    username: username.value,
  }
  //将封装好的对象转换成服务器中sendEmail接口中的json数据格式【后端接口在FastAPI框架下会自动转换成JSON格式传回给前端】
  // register = JSON.stringify(register)
  // let sendEmail = register
  //通过封装的axios请求访问服务器stu_fastapi中定义的发送验证码的接口sendEmail，发送邮箱号给服务器
  proxy.$axios({
    //请求地址
    url: 'users/registerEmail',//请求地址，服务器请求路径
    //请求方式
    method: 'post',
    //请求参数
    data: register,//请求参数的key必须和接口中定义的形参名一致

  }).then(res => { //请求成功后的回调函数
    //获取服务器返回的响应码、响应信息
    let code = res.data.code;
    let msg = res.data.message;
    //逻辑判断【判断响应码是否为200成功响应】
    if (code === 200) {//这里使用===进行严格判断【不仅值要相等，数据类型也要相等——全等】，因为code是数字类型，msg是字符串类型
      //响应成功于是改变isCode变量的值【实现“发送验证码”隐藏，“验证验证码”显示，邮箱号输入框被禁用】
      isCode.value = !isCode.value
      //弹出提示框【内容为响应信息】
      ElMessage.success(msg);
      //保存邮箱号
      sessionStorage.setItem('email', email.value);
    } else {
      //响应失败于是弹出提示框
      ElMessage.error(msg);
    }
  });
}

//定义验证验证码的函数
function checkCode() {
  //将封装好的对象转换成服务器中checkCode接口中的json数据格式【后端接口在FastAPI框架下会自动转换成JSON格式传回给前端】
  // JSON.parse(json) --- 把json转为js对象
  // axios中使用post请求，设置参数的时候用data属性，比如 data: JSON.stringify(checkCode)
  //创建对象
  let payload = {
    username: username.value,
    email: email.value,
    code: code.value,
    password: password.value,
  };
  console.log(payload)
  //通过封装的axios请求访问服务器stu_fastapi中定义的验证验证码的接口checkCode，发送checkCode对象给服务器
  proxy.$axios({
    //请求地址
    url: 'users/checkCode2',
    //请求方式
    method: 'post',
    //请求参数
    data: payload,//请求参数的key必须和接口中定义的形参名一致
  }).then(res => { //请求成功后的回调函数
    //获取服务器返回的响应码、响应信息
    let code = res.data.code;
    let msg = res.data.message;
    let data = res.data.data;
    //逻辑判断【判断响应码是否为200成功响应】
    if (code === 200) {
      //响应成功于是弹出提示框【内容为响应信息】，并跳转页面
      //弹出提示框【内容为响应信息】
      ElMessage.success(msg);
      //验证码正确后跳转到登录页面进行登录
      setTimeout(() => {
        router.push('/');
      }, 1000)
    } else {
      //响应失败于是弹出提示框
      ElMessage.error(msg);
    }

  }).catch(err => {
    // 加上 catch 捕获 422 错误，方便看详情
    console.error("注册失败:", err);
    if (err.response && err.response.data) {
      console.log("后端具体的报错细节:", err.response.data.detail);
    }
  });
}


//跳转返回登录页面函数
function goBack() {
  router.push('/')
}
</script>


<style scoped>
/* 页面整体 - 严格匹配登录页背景 */
.register-container {
  width: 100%;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  /* 改为浅灰到中灰的渐变，与登录页一致 */
  background: linear-gradient(135deg, #f5f5f5, #e0e0e0);
}

/* 卡片 */
.register-card {
  width: 420px;
  border-radius: 18px;
  padding: 10px;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
  transition: 0.3s;
}

/* 鼠标悬停动画 */
.register-card:hover {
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

/* 表单区域 */
.register-form {
  padding: 10px 20px 20px;
}

/* 表单label */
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


/* 注册按钮 - 改为深灰色系 */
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

  /* 新增这两行即可居中 */
  display: block; /* 确保是块级元素 */
  margin-left: auto; /* 左外边距自动 */
  margin-right: auto; /* 右外边距自动 */
}

.submit-btn:hover {
  background: #555555;
}

/* 返回按钮 - 改为深灰色文字 */
.back-btn {
  width: 100%;
  margin-top: 15px;
  color: #555555;
  transition: all 0.3s ease;
}

.back-btn:hover {
  color: #000000;
}

/* 响应式 */
@media (max-width: 600px) {
  .register-card {
    width: 90%;
  }
}
</style>