<template>
  <div>
    <h1>v-bind属性绑定+v-on/@click事件绑定测试</h1>
    <!--表单，通常用于需要用户进行输入的时候-->
    <form>
      <!--表单的输入框，类型为纯文本【字符串】-->
      邮箱号：<input type="text" v-bind:disabled="isDisabled" >
      <!--换行标签-->
      <br>
      <!--//取反实现账号输入框被禁用时验证码输入框不被禁用 -->
      验证码：<input type="text" v-bind:disabled="!isDisabled">
      <br>
      <!--@click：点击事件【绑定】，changeInput：函数名【调用变量改变的函数】-->
      <button @click="changeInput">发送验证码</button>
    </form>

    <h1>v-show条件渲染指令【控制内容显隐】测试</h1>
    <form>
      <!--v-show：控制内容显隐【显示或隐藏】实现点击事件发生后“发送验证码”隐藏，“验证验证码”显示-->
      <button type="button" @click="isShow=!isShow" v-show="isShow">发送验证码</button>
      <button type="button" @click="isShow=!isShow" v-show="!isShow">验证验证码</button>
    </form>

    <h1>v-model双向绑定指令测试</h1>
    <form>
      <!--v-model双向绑定：实现html中标签的内容【输入/选择】始终和绑定的变量是同一个值【即输入内容变量=变量变化/变量变化=标签中的内容变化】-->
      <!--并且将输入框和条件渲染结合【即实现按钮内容显隐&禁用与输入框禁用结合】-->
      <!--动态属性绑定 【v-bind:简写为:】——isCode为ture，则保留disable属性【禁用状态】，isCode为false，则移除disable属性【非禁用状态】-->
      邮箱号：<input type="text" :disabled ="!isCode" v-model="email">
      <br>
      验证码：<input type="text" :disabled="isCode" v-model="code">
      <br>
      <button type="button" @click="sendEmail" v-show="isCode">发送验证码</button>
      <button type="button" @click="checkCode" v-show="!isCode">验证验证码</button>
    </form>

    <h1>v-for循环指令【列表渲染】测试</h1>
    <h3>div</h3>
    <div v-for="(item,index) in message">
          <!--在页面中取出js中定义的变量、v-for循环中的变量等，直接用{{变量名称}}{{}}差值表达式-->
          {{item.content}}    </div>
    <!--一般都是div基本不用表格-->
    <h3>表格</h3>
    <div>
      <table>
        <tr v-for="(item,index) in message">
          <!--在页面中取出js中定义的变量、v-for循环中的变量等，直接用{{变量名称}}{{}}差值表达式-->
          {{item.content}}
        </tr>
      </table>
    </div>

  </div>
</template>

<script setup>
//导入响应式数据 --- 用于定义变量
import {ref} from 'vue';

// let：JavaScript 中定义变量的标识符、isDisabled 变量名字、ref 定义变量的函数、false 变量的默认值
//定义一个布尔类型的变量，默认值为false
let isDisabled = ref(false);//这样子就可以实现账号输入框被禁用

//定义函数【实现】
function changeInput(){
  //改变变量的值,实现账号输入框被禁用时验证码输入框不被禁用【后面绑定按钮实现按一下改变一次即按下按钮实现其中一个输入框被禁用】
  isDisabled.value = !isDisabled.value;
}

//定义控制div显隐的变量【默认显示“发送验证码”】
let isShow = ref(true);
//定义控制输入框是否禁用的变量【默认启用】
let isCode = ref(true);

//定义保存邮箱号和验证码变量【默认值都为空】
let email = ref('');
let code = ref('');

//定义发送验证码的函数
function sendEmail(){
  //改变变量的值,实现“发送验证码”隐藏，“验证验证码”显示
  isCode.value = !isCode.value;
}

//定义验证验证码的函数
function checkCode(){
  //打印邮箱号和验证码的值【这里的打印为console.log()，python中的为print()】
  console.log(email.value,code.value);
}

//定义一个用户和AI问答的变量 —— 是一个数组，数组里面的元素是一个js对象
let message = ref([
    {role: 'assistant', content: '你好，我是AI，你可以向我提问任何问题。'},
    {role: 'user', content: '你叫什么名字？'},
    {role: 'assistant', content: '我叫ChatGPT，一个基于OpenAI的AI模型。'},
    {role: 'user', content: '你喜欢什么书？'},
    {role: 'assistant', content: '我非常喜欢《哈利波特》系列，以及《1984》和《安徒生童话》。'},
    {role: 'user', content: '你喜欢什么电影？'},
    {role: 'assistant', content: '我非常喜欢《唐顿庄园》'}
])

</script>


<style scoped>

</style>