(function() {
  'use strict';

  angular
    .module('horizon.dashboard.identity.myplugin.mypanel', [])
    .controller('horizon.dashboard.identity.myPluginController',
      myPluginController);

  myPluginController.$inject = [ '$http' ];

  function myPluginController($http) {
    var ctrl = this;
    ctrl.items = [
      { name: 'abc', id: 123 },
      { name: 'efg', id: 345 },
      { name: 'hij', id: 678 }
    ];
  }

  // 채팅 컴포넌트 초기화
  $(document).ready(function() {
    console.log('Chat component initialization started');
    
    // chat-toggle 요소 확인
    setTimeout(function() {
      var chatToggle = $('#chat-toggle');
      console.log('Chat toggle element found:', chatToggle.length > 0);
      console.log('Chat toggle element:', chatToggle);
      
      if (chatToggle.length === 0) {
        console.warn('chat-toggle element not found, checking all extensible-header-section elements');
        $('.extensible-header-section').each(function(i, el) {
          console.log('Found extensible-header-section:', el, $(el).text());
        });
      }
    }, 1000);
    
    // 전역 함수 업데이트
    window.toggleChat = function() {
      console.log('Global toggleChat function called');
      $('#chat-widget').toggle();
    };
    
    // 채팅 컴포넌트 HTML 추가
    $('body').append(`
      <div id="chat-widget" style="display: none; position: fixed; bottom: 20px; right: 20px; min-width: 350px; max-width: 1400px; width: auto; height: auto; min-height: 400px; max-height: 600px; background: white; border: 1px solid #ccc; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 9999;">
        <div style="background: #337ab7; color: white; padding: 10px; border-radius: 8px 8px 0 0; display: flex; justify-content: space-between; align-items: center;">
          <span>💬 AI Assistant</span>
          <button id="chat-close" style="background: none; border: none; color: white; font-size: 18px; cursor: pointer;">×</button>
        </div>
        <div id="chat-messages" style="height: 300px; min-height: 300px; max-height: 500px; overflow-y: auto; padding: 10px; border-bottom: 1px solid #eee;">
          <div style="color: #666; text-align: center; margin-top: 50px;">채팅을 시작해보세요!</div>
        </div>
        <div style="padding: 10px; display: flex;">
          <input id="chat-input" type="text" placeholder="메시지를 입력하세요..." style="flex: 1; padding: 8px; border: 1px solid #ccc; border-radius: 4px; margin-right: 8px;">
          <button id="chat-send" style="padding: 8px 16px; background: #337ab7; color: white; border: none; border-radius: 4px; cursor: pointer;">전송</button>
        </div>
      </div>
    `);

    // 채팅 토글 이벤트 - 여러 방법으로 시도
    $(document).on('click', '#chat-toggle', function(e) {
      console.log('Direct chat-toggle clicked');
      e.preventDefault();
      $('#chat-widget').toggle();
    });

    // extensible-header-section 내부 요소 클릭 이벤트
    $(document).on('click', '.extensible-header-section', function(e) {
      console.log('Extensible header section clicked:', this);
      console.log('Clicked element text:', $(this).text());
      if ($(this).text().includes('AI Assistant')) {
        console.log('AI Assistant clicked, toggling chat widget');
        e.preventDefault();
        $('#chat-widget').toggle();
      }
    });

    // 전체 문서에서 AI Assistant 텍스트 클릭 감지
    $(document).on('click', function(e) {
      if ($(e.target).text().includes('AI Assistant') || $(e.target).closest('*:contains("AI Assistant")').length > 0) {
        $('#chat-widget').toggle();
      }
    });

    // 채팅 닫기 이벤트
    $(document).on('click', '#chat-close', function() {
      $('#chat-widget').hide();
    });

    // 메시지 전송 이벤트
    $(document).on('click', '#chat-send', function() {
      sendMessage();
    });

    $(document).on('keypress', '#chat-input', function(e) {
      if (e.which === 13) {
        sendMessage();
      }
    });

        // Get CSRF token
    function getCookie(name) {
      let cookieValue = null;
      if (document.cookie && document.cookie !== '') {
          const cookies = document.cookie.split(';');
          for (let i = 0; i < cookies.length; i++) {
              const cookie = cookies[i].trim();
              if (cookie.substring(0, name.length + 1) === (name + '=')) {
                  cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                  break;
              }
          }
      }
      return cookieValue;
    }

    function sendMessage() {
      var message = $('#chat-input').val().trim();
      if (message) {
        // 사용자 메시지 추가
        $('#chat-messages').append(`
          <div style="margin-bottom: 10px; text-align: right;">
            <div style="background: #337ab7; color: white; padding: 8px 12px; border-radius: 18px; display: inline-block; max-width: 70%;">${message}</div>
          </div>
        `);

        // 로딩 인디케이터 추가
        $('#chat-messages').append(`
          <div id="loading-indicator" style="margin-bottom: 10px;">
            <div style="background: #f1f1f1; padding: 8px 12px; border-radius: 18px; display: inline-block; max-width: 70%;">
              <span style="color: #666;">입력 중...</span>
            </div>
          </div>
        `);

        // MCP API 호출
        $.ajax({
          url: '/api/mcp/chat/',
          type: 'POST',
          contentType: 'application/json',
          headers: {
            'X-CSRFToken': getCookie('csrftoken')
          },
          data: JSON.stringify({
            action: 'send_message',
            message: message
          }),
          success: function(response) {
            $('#loading-indicator').remove();
            console.log('API response received:', response);
            var responseText = response.message || response.error || '응답을 받지 못했습니다.';
            $('#chat-messages').append(`
              <div style="margin-bottom: 10px;">
                <div style="background: #f1f1f1; padding: 8px 12px; border-radius: 18px; display: inline-block; max-width: 90%;">${responseText}</div>
              </div>
            `);
            $('#chat-messages').scrollTop($('#chat-messages')[0].scrollHeight);
          },
          error: function() {
            $('#loading-indicator').remove();
            $('#chat-messages').append(`
              <div style="margin-bottom: 10px;">
                <div style="background: #ffebee; color: #c62828; padding: 8px 12px; border-radius: 18px; display: inline-block; max-width: 70%;">연결 오류가 발생했습니다.</div>
              </div>
            `);
            $('#chat-messages').scrollTop($('#chat-messages')[0].scrollHeight);
          }
        });

        $('#chat-input').val('');
        $('#chat-messages').scrollTop($('#chat-messages')[0].scrollHeight);
      }
    }
  });

  // 채팅창 크기 조정 함수 추가
    function adjustChatSize() {
      // 메시지들의 실제 너비 계산
      var maxWidth = 350; // 최소 너비
      $('#chat-messages > div').each(function() {
        var messageWidth = $(this).find('> div').outerWidth(true);
        if (messageWidth > maxWidth) {
          maxWidth = messageWidth;
        }
      });

      // 여유 공간 추가 (패딩, 스크롤바 등)
      maxWidth += 80;

      // 최대 너비 제한
      if (maxWidth > 1400) maxWidth = 1400;

      // 채팅창 너비 적용
      $('#chat-widget').animate({
        width: maxWidth + 'px'
      }, 200);

      // 메시지 높이에 따라 chat-messages 높이 조정
      var contentHeight = $('#chat-messages')[0].scrollHeight;
      var currentHeight = $('#chat-messages').height();

      if (contentHeight > 300 && contentHeight < 500) {
        $('#chat-messages').animate({
          height: contentHeight + 'px'
        }, 200);
      }
    }

})();