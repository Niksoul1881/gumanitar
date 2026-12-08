import '../../site/style.css';
import './preview.css';

export default {
  globalTypes: {
    theme: {
      description: 'Цветовая тема энциклопедии',
      toolbar: { title: 'Тема', icon: 'circlehollow', items: [{value:'light',title:'Светлая'},{value:'dark',title:'Тёмная'}] },
    },
  },
  initialGlobals: { theme: 'light' },
  decorators: [(story, context) => {
    document.documentElement.dataset.theme = context.globals.theme === 'dark' ? 'dark' : 'light';
    document.documentElement.lang = 'ru';
    return story();
  }],
  parameters: { layout: 'fullscreen' },
};
