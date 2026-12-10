'use strict';
const test=require('node:test');const assert=require('node:assert/strict');
const {matchCommand}=require('../src/commands.js');
test('maps approved app launcher phrases',()=>{assert.deepEqual(matchCommand('Open Notepad'),{type:'launch',target:'notepad'});assert.deepEqual(matchCommand('launch Google Chrome'),{type:'launch',target:'chrome'});});
test('maps approved settings shortcuts',()=>{assert.deepEqual(matchCommand('open Wi-Fi settings'),{type:'settings',target:'network'});assert.deepEqual(matchCommand('show sound settings'),{type:'settings',target:'sound'});});
test('maps PC lock',()=>{assert.deepEqual(matchCommand('lock my PC'),{type:'lock'});});
test('rejects unknown and terminal commands',()=>{assert.equal(matchCommand('run powershell Remove-Item'),null);assert.equal(matchCommand('open random-app'),null);});
